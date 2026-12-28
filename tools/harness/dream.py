"""What a dream needs from this machine's Claude Code transcripts (`just dream`).

--due        prints a line when a dream is due or unread sessions are about to be deleted,
             and nothing otherwise
--extract    writes the conversations since the last dream, only what the developer and the
             agent wrote, to a new temporary folder that only this account can read
--done TIME  notes that a dream has read the sessions until then, in the Git folder that
             all worktrees share, with one note for each place where transcripts are kept

The rules are in docs/harness/collaboration/dreaming.md. The transcripts' format is
undocumented, so anything in a conversation that may be the developer's or the agent's words,
but can't be told for sure, is an error rather than left out.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

from repository import Problem, git, root, run, shared_git_folder

DUE_SESSIONS = 10
# Claude Code deletes a transcript that wasn't used for this long (cleanupPeriodDays).
KEPT_FOR = timedelta(days=30)
EXPIRY_NOTICE = timedelta(days=10)
PASTE_LIMIT = 3000

DEVELOPER, AGENT = "DEVELOPER", "AGENT"

# What Claude Code and the editor write into the developer's messages, each in tags of its own.
ADDED = "system-reminder|ide_opened_file|ide_selection|ide-context|local-command-(?:stdout|stderr)"
# What Claude Code also writes, but into messages of its own. In one of the developer's, such
# tags are words about them, and what is between two mentions is the developer's.
NOTES = f"{ADDED}|local-command-caveat|bash-(?:stdout|stderr)|task-notification|user-prompt-submit-hook"

COMMAND = "command-(?:name|message|args)|bash-input"


class UnknownFormat(Exception):
    pass


@dataclass(frozen=True)
class Message:
    time: datetime
    speaker: str
    text: str
    copied: bool = False
    """Whether a resumed or forked session took it over from another one."""


@dataclass(frozen=True)
class Session:
    id: str
    folder: str | None
    messages: tuple[Message, ...]
    last_used: datetime


# Reading a transcript: one JSON object per line.


def read_session(id: str, lines: list[str], last_used: datetime) -> Session:
    records = []
    lines = [line for line in lines if line.strip()]
    for number, line in enumerate(lines, 1):
        try:
            record = json.loads(line)
        except ValueError as error:
            if number == len(lines):
                break  # The session is still writing it.
            raise UnknownFormat(f"record {number}: not JSON: {error}") from None
        if not isinstance(record, dict):
            raise UnknownFormat(f"record {number}: not an object")
        records.append(record)

    # A prompt of `claude -p` says so, but not one queued in the same session. That is the
    # script's only when the session started with one, and until the developer takes it over.
    scripted = next((is_scripted(record) for record in records if is_message(record)), False)
    messages: list[Message] = []
    folder = None
    has_origin = scripted
    developer_wrote = False
    for number, record in enumerate(records, 1):
        try:
            folder = folder or record.get("cwd")
            attachment = record.get("attachment")
            has_origin = has_origin or bool(record.get("origin") or (isinstance(attachment, dict) and attachment.get("origin")) or is_command(record))
            developer_wrote = developer_wrote or is_developer(record.get("origin"), known=False) or (is_command(record) and not is_scripted(record))
            found = messages_of(record, scripted and not developer_wrote)
            developer_wrote = developer_wrote or any(message.speaker == DEVELOPER for message in found)
            messages += found
        except UnknownFormat as error:
            raise UnknownFormat(f"record {number}: {error}") from None
    # Otherwise what the developer typed would be missing without a word.
    if messages and not has_origin and all(message.speaker == AGENT for message in messages):
        raise UnknownFormat("nothing says who wrote what: no record has an origin")
    if messages and not folder:
        raise UnknownFormat("no record names the session's folder")
    return Session(id, folder, tuple(messages), last_used)


def messages_of(record: dict, scripted: bool) -> list[Message]:
    kind = record.get("type")
    if record.get("isSidechain"):
        return []
    if kind == "assistant":
        speaker, texts = AGENT, agent_texts(record)
    elif kind == "user":
        speaker, texts = DEVELOPER, developer_texts(record)
    elif kind == "attachment":
        speaker, texts = DEVELOPER, queued_texts(record, scripted)
    elif is_developer(record.get("origin"), known=False):
        raise UnknownFormat(f'a message of the developer in a record of an unknown kind, "{kind}"')
    else:
        return []
    texts = [text.strip() for text in texts if text.strip()]
    if not texts:
        return []
    time = parse_time(record.get("timestamp"))
    if time is None:
        raise UnknownFormat(f'a "{kind}" record without a time')
    return [Message(time, speaker, text, bool(record.get("forkedFrom"))) for text in texts]


def agent_texts(record: dict) -> list[str]:
    if record.get("isApiErrorMessage"):
        return []
    # Some tools run on Anthropic's side: their results are in the agent's own message.
    content = content_of(record)
    results = {block["type"] for block in content if isinstance(block, dict) and str(block.get("type")).endswith("_tool_result")} if isinstance(content, list) else set()
    return text_blocks(content, {"thinking", "redacted_thinking", "tool_use", "server_tool_use"} | results)


def developer_texts(record: dict) -> list[str]:
    # The summary of a compacted conversation, and what Claude Code adds by itself.
    if record.get("isCompactSummary") or record.get("isMeta"):
        return []
    content = content_of(record)
    typed = is_developer(record.get("origin"))
    results = [block for block in content if isinstance(block, dict) and block.get("type") == "tool_result"] if isinstance(content, list) else []
    if results:
        texts = answers(record.get("toolUseResult"))
        if record.get("toolDenialKind") == "user-rejected":
            for block in results:
                refusal = "\n".join(text_blocks(block.get("content"), {"image", "document"}))
                reason = re.search(r"the user said:\s*([\s\S]*)", refusal)
                texts += [f"(refused a step)\n{reason[1]}"] if reason else []
        beside = text_blocks(content, {"tool_result", "image", "document"})
        if typed:
            texts += [typed_text(text) for text in beside]
        elif record.get("origin") is None and not is_note("\n".join(beside)):
            raise UnknownFormat("a message beside a tool's result that doesn't say who wrote it")
        return texts
    text = "\n".join(text_blocks(content, {"image", "document"}))
    if is_scripted(record):
        return []
    if typed:
        return [typed_text(text)]
    # Some commands have no origin, and neither do Claude Code's own notes.
    if is_command(record):
        return [typed_text(text)]
    if record.get("origin") is None and not is_note(text):
        raise UnknownFormat("a message that doesn't say who wrote it")
    return []


def is_scripted(record: dict) -> bool:
    """Whether this is the prompt of `claude -p`, which scripts and agents use: no conversation with the developer."""
    # Not by "entrypoint": when an agent runs it, that can be the one of the agent's own session.
    return record.get("origin") is None and record.get("turnOrigin") == "sdk"


def is_command(record: dict) -> bool:
    """Whether this is a command that the developer typed, recorded without an origin."""
    return record.get("type") == "user" and record.get("origin") is None and not record.get("isMeta") and starts_as_command(text_of(record))


def is_message(record: dict) -> bool:
    """Whether someone, or a script, wrote this to the agent."""
    if record.get("type") != "user" or any(record.get(key) for key in ("isMeta", "isSidechain", "isCompactSummary")):
        return False
    return not is_note(text_of(record))


def text_of(record: dict) -> str:
    """The text of a record, whatever else it holds."""
    message = record.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return content
    texts = [block.get("text") for block in content if isinstance(block, dict)] if isinstance(content, list) else []
    return "\n".join(text for text in texts if isinstance(text, str))


def starts_as_command(text: str) -> bool:
    """Whether this is the record of a command, or of one for the shell. Elsewhere than at the start, someone only quotes it."""
    return bool(re.match(rf"\s*<(?:{COMMAND})>", without_notes(text)))


def is_note(text: str) -> bool:
    """Whether Claude Code wrote this text itself: "[Request interrupted by user]", or only what it puts into tags."""
    return bool(re.fullmatch(r"(?:\s*\[Request interrupted by user[^\]]*\])*\s*", without_notes(text)))


def queued_texts(record: dict, scripted: bool) -> list[str]:
    """Messages the developer sent while the agent was working."""
    attachment = record.get("attachment")
    if not isinstance(attachment, dict):
        return []
    if attachment.get("type") != "queued_command":
        if is_developer(attachment.get("origin"), known=False):
            raise UnknownFormat(f'a message of the developer in an attachment of an unknown kind, "{attachment.get("type")}"')
        return []
    origin, mode = attachment.get("origin"), attachment.get("commandMode")
    if origin is None and (attachment.get("isMeta") or mode == "task-notification"):
        return []
    if origin is not None and not is_developer(origin):
        return []
    text = "\n".join(text_blocks(attachment.get("prompt"), {"image", "document"}))
    if origin is not None:
        return [typed_text(text)]
    if starts_as_command(text):
        return [typed_text(text)]
    # Only the developer types commands for the shell.
    if mode == "bash":
        return [f"! {text.strip()}"]
    if scripted or is_note(text):
        return []
    raise UnknownFormat("a message sent while the agent was working that doesn't say who wrote it")


def is_developer(origin: object, known: bool = True) -> bool:
    if origin is None:
        return False
    kind = origin.get("kind") if isinstance(origin, dict) else origin
    if kind == "human":
        return True
    if kind in ("peer", "task-notification") or not known:
        return False
    raise UnknownFormat(f'a message from an unknown origin, "{kind}"')


def content_of(record: dict) -> object:
    message = record.get("message")
    if not isinstance(message, dict) or message.get("content") is None:
        raise UnknownFormat(f'a "{record.get("type")}" record without content')
    return message["content"]


def text_blocks(content: object, left_out: set[str]) -> list[str]:
    if isinstance(content, str):
        return [content]
    if not isinstance(content, list):
        raise UnknownFormat("content that is neither text nor a list")
    texts = []
    for block in content:
        kind = block.get("type") if isinstance(block, dict) else type(block).__name__
        if kind == "text" and isinstance(block.get("text"), str):
            texts.append(block["text"])
        elif kind not in left_out:
            raise UnknownFormat(f'content of an unknown type, "{kind}"')
    return texts


def answers(result: object) -> list[str]:
    """The developer's answers to the agent's questions, which are recorded as a tool's result."""
    if not isinstance(result, dict) or "questions" not in result or "answers" not in result:
        return []
    if not isinstance(result["answers"], dict):
        raise UnknownFormat("answers of an unknown shape")
    notes = result.get("annotations")
    texts = []
    for question, answer in result["answers"].items():
        note = notes.get(question) if isinstance(notes, dict) else None
        note = note.get("notes") if isinstance(note, dict) else None
        texts.append(f"(asked: {question})\n{answer}" + (f"\n(note: {note})" if note else ""))
    return texts


def without_notes(text: str) -> str:
    return re.sub(rf"<({NOTES})\b[^>]*>[\s\S]*?</\1\b[^>]*>", "", text)


PASTED = r"<pasted_content\b[^>]*>([\s\S]*?)</pasted_content\b[^>]*>"


def typed_text(text: str) -> str:
    """What the developer typed: without what the editor adds, and of a paste only the start."""
    command = command_typed(text)
    if command is None:
        # What is added starts a line, and its next closing tag is its own. Elsewhere, and in a
        # paste, someone writes about such a tag.
        added = rf"^[ \t]*(?:<({ADDED})\b[^>]*>(?:(?!<\2\b)[\s\S])*?</\2\b[^>]*>[ \t]*)+"
        text = re.sub(f"{PASTED}|{added}", lambda match: match[0] if match[1] is not None else "", text, flags=re.MULTILINE)
    else:
        text = command
    return re.sub(PASTED, lambda paste: start_of(paste[1].strip()), text).strip()


def command_typed(text: str) -> str | None:
    """A command as the developer typed it, or None when the text isn't just the record of one.

    The record is nothing but its tags, with Claude Code's notes before or after it. With
    other text, the developer quotes one. Within it, all words are the developer's.
    """
    record = text[re.match(rf"(?:\s*<({NOTES})\b[^>]*>[\s\S]*?</\1\b[^>]*>)*\s*", text).end() :]
    # For the shell, typed after "!".
    shell = re.match(r"<bash-input>([\s\S]*)</bash-input>", record)
    command = shell or re.match(r"(?:<command-(?:name|message)>[^<]*</command-(?:name|message)>\s*)+(?:<command-args>([\s\S]*)</command-args>)?", record)
    if not command or without_notes(record[command.end() :]).strip():
        return None
    typed = (command[1] or "").strip()
    if shell:
        return f"! {typed}"
    name = re.search(r"<command-name>([^<]*)", record)
    # Without anything typed after it, a command says nothing worth reading.
    return None if not name else f"{name[1]} {typed}" if typed else ""


def start_of(paste: str) -> str:
    if len(paste) <= PASTE_LIMIT:
        return f"(pasted) {paste}"
    return f"(pasted, the first {PASTE_LIMIT} of {len(paste)} characters) {paste[:PASTE_LIMIT]}"


# Which sessions a dream reads, and when one is due.


def new_sessions(sessions: list[Session], since: datetime | None, until: datetime) -> list[Session]:
    """The sessions in which the developer said something since the last dream, oldest first.

    What a resumed or forked session copied stays only in the session it comes from, or in
    one of the copies when that one is gone.
    """

    def key(message: Message) -> tuple:
        return message.time, message.speaker, message.text

    seen = {key(message) for session in sessions for message in session.messages if not message.copied}
    result = []
    for session in sessions:
        kept = []
        for message in session.messages:
            if message.time > until or (since is not None and message.time <= since):
                continue
            if message.copied:
                if key(message) in seen:
                    continue
                seen.add(key(message))
            kept.append(message)
        kept.sort(key=lambda message: message.time)
        said = [message.text for message in kept if message.speaker == DEVELOPER]
        # An editor's own checks of a command are recorded as if the developer had typed them.
        if not all(re.match(r"Operation: .*\n+Command:\n<untrusted_data_", text) for text in said):
            result.append(replace(session, messages=tuple(kept)))
    return sorted(result, key=lambda session: session.messages[0].time)


def due_line(sessions: list[Session], last: datetime | None, now: datetime) -> str | None:
    if len(sessions) >= DUE_SESSIONS:
        since = f" since the last one, on {last:%Y-%m-%d}" if last else ""
        return f"A dream is due: {len(sessions)} unread sessions{since}. The developer starts it with /dream."
    ends = sorted(session.last_used + KEPT_FOR for session in sessions)
    ends = [end for end in ends if now >= end - EXPIRY_NOTICE]
    if not ends:
        return None
    count = "1 unread session" if len(ends) == 1 else f"{len(ends)} unread sessions"
    return f"No dream is due, but Claude Code deletes {count} from {ends[0]:%Y-%m-%d} on. To read them first, start /dream."


def session_text(session: Session) -> str:
    first, last = session.messages[0].time, session.messages[-1].time
    parts = [f"Session {session.id}, {first:%Y-%m-%d} to {last:%Y-%m-%d}, times in UTC"]
    parts += [f"[{message.time:%Y-%m-%d %H:%M}] {message.speaker}:\n{message.text}" for message in session.messages]
    return "\n\n".join(parts) + "\n"


def parse_time(text: object) -> datetime | None:
    """A time in UTC such as 2026-12-31T18:00:00Z."""
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,6})?Z", text.strip()):
        return None
    seconds, _, fraction = text.strip()[:-1].partition(".")
    try:
        time = datetime.strptime(seconds, "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None
    return time.replace(microsecond=int(fraction.ljust(6, "0")) if fraction else 0, tzinfo=timezone.utc)


def folder_of(lines: list[str]) -> str | None:
    """The folder a session started in, whatever else its transcript holds."""
    for line in lines:
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict) and isinstance(record.get("cwd"), str):
            return record["cwd"]
    return None


def is_inside(folder: str | None, roots: list[str]) -> bool:
    return folder is not None and any(folder == root or folder.startswith(f"{root}/") for root in roots)


# This machine's files.


def claude_folder() -> Path:
    """Where Claude Code keeps its files, among them the transcripts."""
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def dream_note() -> Path:
    """Where it says how far the last dream read.

    A container and its host share the project's Git folder, but have transcripts of their
    own: with one note for both, a dream on one side would hide the other's unread sessions.
    """
    claude = claude_folder()
    return shared_git_folder() / ("last-dream" + ("" if claude == Path.home() / ".claude" else folder_name(str(claude))))


def folder_name(path: str) -> str:
    """The name Claude Code gives to the folder of a path."""
    return re.sub(r"[^a-zA-Z0-9]", "-", path)


def last_dream(file: Path) -> datetime | None:
    if not file.exists():
        return None
    time = parse_time(file.read_text(encoding="utf-8"))
    if time is None:
        raise Problem(f"{file} should hold a time such as 2026-12-31T18:00:00Z.")
    return time


def read_sessions(since: datetime | None) -> list[Session]:
    """The project's sessions, from every worktree, that were used since then."""
    roots = [line[len("worktree ") :] for line in git("worktree", "list", "--porcelain").splitlines() if line.startswith("worktree ")]
    projects = claude_folder() / "projects"
    if not projects.is_dir():
        raise Problem(f"dream: no transcripts: {projects} not found.")
    # Claude Code names a folder after the path a session started in. Another project's
    # name can start the same way, so the sessions' own folder decides.
    # A project that is a submodule isn't in Git's list of worktrees.
    roots += [str(root())]
    names = tuple(folder_name(path) for path in roots)
    sessions = []
    for folder in projects.iterdir():
        if not folder.name.startswith(names):
            continue
        for file in folder.glob("*.jsonl"):
            last_used = datetime.fromtimestamp(file.stat().st_mtime, timezone.utc)
            if since is not None and last_used < since:
                continue
            lines = file.read_text(encoding="utf-8", errors="replace").split("\n")
            started_in = folder_of(lines)
            # Without a folder, only a transcript in exactly this project's place is an error.
            if not is_inside(started_in, roots) and (started_in is not None or folder.name not in names):
                continue
            try:
                sessions.append(read_session(file.stem, lines, last_used))
            except UnknownFormat as error:
                raise Problem(
                    f"dream: {file}, {error}.",
                    "Claude Code may have changed its transcripts: adapt tools/harness/dream.py. Nothing was written.",
                ) from None
    return sessions


def extract(sessions: list[Session], now: datetime) -> None:
    if not sessions:
        print("dream: no sessions since the last dream.")
        return
    folder = Path(tempfile.mkdtemp(prefix="dream-"))
    print(f"Folder: {folder} (delete it when the dream is done)")
    print(f"Read until: {format_time(now)} (for --done, and the log)\n")
    total = 0
    for session in sessions:
        text = session_text(session)
        # A session that moved to a worktree can have a transcript in two places.
        name = base = f"{session.messages[0].time:%Y-%m-%d}_{session.id}"
        part = 1
        while (folder / f"{name}.txt").exists():
            part += 1
            name = f"{base}_{part}"
        name += ".txt"
        (folder / name).write_text(text, encoding="utf-8")
        total += len(text)
        print(f"{name}  {len(text):>9,} characters, until {session.messages[-1].time:%Y-%m-%d}")
    print(f"\n{len(sessions)} sessions, {total:,} characters.")


def format_time(time: datetime) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main(args: list[str]) -> None:
    now = datetime.now(timezone.utc)
    note = dream_note()
    last = last_dream(note)
    if len(args) == 2 and args[0] == "--done":
        time = parse_time(args[1])
        if time is None:
            raise Problem(f'dream: "{args[1]}" is not a time such as 2026-12-31T18:00:00Z.')
        if time > now:
            raise Problem(f"dream: {args[1]} is in the future.")
        if last and time < last:
            raise Problem(f"dream: the last dream already read until {format_time(last)}.")
        note.write_text(f"{format_time(time)}\n", encoding="utf-8")
        print(f"dream: the next one starts from {format_time(time)}.")
    elif args == ["--extract"]:
        extract(new_sessions(read_sessions(last), last, now), now)
    elif args == ["--due"]:
        line = due_line(new_sessions(read_sessions(last), last, now), last, now)
        if line:
            print(line)
    else:
        raise Problem("Usage: just dream --due | --extract | --done TIME")


if __name__ == "__main__":
    run(main)
