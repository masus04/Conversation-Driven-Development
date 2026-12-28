import json
import os
import re
import stat
import time
import unittest
from datetime import datetime, timedelta, timezone

from support import ProjectTest

HUMAN = {"kind": "human"}


def ago(hours):
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def record(kind, content, hours, **more):
    return {"type": kind, "message": {"role": kind, "content": content}, "timestamp": ago(hours), "isSidechain": False, **more}


def text(words):
    return [{"type": "text", "text": words}]


def developer(words, hours=5):
    return record("user", text(words), hours, origin=HUMAN)


def agent(words, hours=5):
    return record("assistant", text(words), hours)


class DreamTest(ProjectTest):
    def setUp(self):
        super().setUp()
        self.in_container()

    def in_container(self):
        """From here on, the transcripts are where CLAUDE_CONFIG_DIR says."""
        self.config = self.outside / "claude"
        self.env["CLAUDE_CONFIG_DIR"] = str(self.config)

    def on_host(self):
        """From here on, the transcripts are in the home folder, a temporary one."""
        self.config = self.outside / "home/.claude"
        self.env["HOME"] = str(self.config.parent)
        del self.env["CLAUDE_CONFIG_DIR"]

    def session(self, name, *records, folder=None, unused_days=0, cwd=True):
        """A transcript as Claude Code writes it, for a session started in the folder."""
        folder = folder or self.main
        where = {"cwd": str(folder)} if cwd else {}
        path = self.config / "projects" / re.sub("[^A-Za-z0-9]", "-", str(folder)) / f"{name}.jsonl"
        self.write(path, "".join(json.dumps({**where, **each}) + "\n" for each in records))
        last_used = time.time() - unused_days * 86400
        os.utime(path, (last_used, last_used))

    def extract(self):
        """The text of all extracted sessions, and the time until which they were read."""
        output = self.script("dream.py", "--extract")
        if "Folder: " not in output:
            return "", None
        self.folder = self.outside / re.search(r"Folder: (\S+)", output)[1]
        return "\n".join(file.read_text() for file in sorted(self.folder.iterdir())), re.search(r"Read until: (\S+)", output)[1]

    def test_a_dream_is_due_after_ten_sessions_with_a_conversation(self):
        self.session("empty", {"type": "mode", "mode": "normal"})
        for number in range(9):
            self.session(f"s{number}", developer("hello"))
        self.assertEqual(self.script("dream.py", "--due"), "")
        self.session("s9", developer("hello"))
        self.assertEqual(len(self.script("dream.py", "--due").splitlines()), 1)

    def test_unread_sessions_are_mentioned_before_they_are_deleted(self):
        self.session("recent", developer("hello"), unused_days=1)
        self.assertEqual(self.script("dream.py", "--due"), "")
        self.session("old", developer("hello"), unused_days=28)
        self.assertEqual(len(self.script("dream.py", "--due").splitlines()), 1)
        self.script("dream.py", "--done", ago(1))
        self.assertEqual(self.script("dream.py", "--due"), "")

    def test_the_extract_has_only_what_the_developer_and_the_agent_wrote(self):
        def queued(prompt, mode, **more):
            return {"type": "attachment", "timestamp": ago(4), "attachment": {"type": "queued_command", "prompt": prompt, "commandMode": mode, **more}}

        self.session(
            "s",
            {"type": "mode", "mode": "normal"},
            developer("KEEP the request"),
            agent("KEEP the answer"),
            record("assistant", [{"type": "thinking", "thinking": "NOISE", "signature": "x"}], 5),
            record("assistant", [{"type": "tool_use", "id": "1", "name": "Bash", "input": {"command": "NOISE"}}], 5),
            record("user", [{"type": "tool_result", "tool_use_id": "1", "content": "NOISE"}], 5),
            record("user", "NOISE from another agent", 4, isMeta=True, origin={"kind": "peer"}),
            record("user", "NOISE summary", 4, isCompactSummary=True, isVisibleInTranscriptOnly=True),
            queued(text("KEEP the remark made while the agent worked"), "prompt", origin=HUMAN, humanTurn=True),
            queued("NOISE from a task", "task-notification", origin={"kind": "task-notification"}),
        )
        self.session("s/subagents/agent-1", developer("NOISE for a subagent"), agent("NOISE from a subagent"))
        extract, _ = self.extract()
        self.assertEqual(extract.count("KEEP"), 3)
        self.assertNotIn("NOISE", extract)

    def test_only_this_account_can_read_the_extract(self):
        self.session("s", developer("hello"))
        self.extract()
        self.assertEqual(stat.S_IMODE(self.folder.stat().st_mode), 0o700)

    def test_sessions_of_all_worktrees_count_also_removed_ones_but_no_other_project(self):
        self.commit("start")
        self.git("worktree", "add", "-q", "-b", "APP-0001", str(self.outside / "elsewhere"))
        self.session("same-name", developer("in the main checkout"))
        self.session("same-name", developer("in a removed worktree"), folder=self.main / ".claude/worktrees/APP-0002")
        self.session("other", developer("in a worktree elsewhere"), folder=self.outside / "elsewhere")
        self.session("foreign", developer("in another project"), folder=self.outside / "app-two")
        extract, _ = self.extract()
        for place in ("the main checkout", "a removed worktree", "a worktree elsewhere"):
            self.assertIn(place, extract)
        self.assertNotIn("another project", extract)

    def test_the_next_dream_starts_where_the_last_one_stopped_in_every_worktree(self):
        self.commit("start")
        worktree = self.outside / "elsewhere"
        self.git("worktree", "add", "-q", "-b", "APP-0001", str(worktree))
        self.session("s", developer("first part"))
        _, until = self.extract()
        self.script("dream.py", "--done", until, cwd=worktree)
        self.assertEqual(self.extract(), ("", None))
        self.session("s", developer("first part"), developer("second part", hours=0))
        extract, _ = self.extract()
        self.assertIn("second part", extract)
        self.assertNotIn("first part", extract)
        self.assertEqual(self.git("status", "--short"), "")

    def test_a_session_of_claude_p_is_no_conversation_with_the_developer(self):
        # As an agent in the editor starts it, with a prompt or with a command.
        prompt = record("user", text("sent by a script"), 28 * 24, entrypoint="claude-vscode", promptSource="sdk", turnOrigin="sdk")
        command = record("user", "<command-name>/review</command-name><command-args>sent by a script</command-args>", 28 * 24, turnOrigin="sdk")
        for name, sent in (("prompt", prompt), ("command", command)):
            self.session(name, sent, agent("done", hours=28 * 24), unused_days=28)
        self.assertEqual(self.script("dream.py", "--due"), "")
        self.assertEqual(self.extract(), ("", None))
        self.session("resumed", prompt, {**developer("typed later"), "promptSource": "sdk", "turnOrigin": "human"})
        extract, _ = self.extract()
        self.assertIn("typed later", extract)
        self.assertNotIn("sent by a script", extract)

    def test_a_prompt_that_only_resembles_one_of_claude_p_is_an_error_rather_than_left_out(self):
        self.session("s", record("user", text("perhaps typed"), 5, entrypoint="sdk-cli", promptSource="sdk"), agent("done", hours=4))
        self.assertIn("doesn't say who wrote it", self.script("dream.py", "--extract", fails=True))

    def test_a_dream_on_the_host_and_one_in_a_container_leave_each_others_sessions_unread(self):
        day = 24
        self.session("s", developer("early in the container", hours=28 * day), unused_days=28)
        self.on_host()
        self.session("s", developer("early on the host", hours=28 * day), unused_days=28)
        self.script("dream.py", "--done", ago(27 * day))
        self.assertEqual(self.script("dream.py", "--due"), "")
        self.assertEqual(self.extract(), ("", None))
        self.session("later", developer("late on the host", hours=26 * day), unused_days=26)

        self.in_container()
        self.assertEqual(len(self.script("dream.py", "--due").splitlines()), 1)
        self.assertIn("early in the container", self.extract()[0])
        self.script("dream.py", "--done", ago(1))
        self.assertEqual(self.script("dream.py", "--due"), "")
        self.assertEqual(self.extract(), ("", None))

        self.on_host()
        self.assertEqual(len(self.script("dream.py", "--due").splitlines()), 1)
        extract, _ = self.extract()
        self.assertIn("late on the host", extract)
        self.assertNotIn("early on the host", extract)

    def test_on_the_host_a_note_from_before_containers_counts_until_the_next_dream_in_any_worktree(self):
        self.commit("start")
        worktree = self.outside / "elsewhere"
        self.git("worktree", "add", "-q", "-b", "APP-0001", str(worktree))
        self.on_host()
        self.session("read", developer("before the note"))
        self.session("unread", developer("after the note", hours=2))
        self.write(".git/last-dream", ago(3) + "\n")
        extract, _ = self.extract()
        self.assertIn("after the note", extract)
        self.assertNotIn("before the note", extract)
        self.script("dream.py", "--done", ago(1), cwd=worktree)
        self.assertEqual(self.extract(), ("", None))

    def test_a_time_that_would_skip_sessions_is_refused(self):
        self.session("s", developer("hello"))
        for wrong in ("yesterday", "2999-01-01T00:00:00Z"):
            self.script("dream.py", "--done", wrong, fails=True)
        self.assertIn("hello", self.extract()[0])

    def test_unknown_content_is_an_error_and_nothing_is_extracted(self):
        self.session("known", developer("hello"))
        for unknown in (
            record("user", [{"type": "hologram"}], 5, origin=HUMAN),
            record("assistant", [{"type": "hologram"}], 5),
            record("user", text("hello"), 5, origin={"kind": "martian"}),
        ):
            with self.subTest(unknown):
                self.session("s", developer("hello"), unknown)
                self.script("dream.py", "--extract", fails=True)
                self.assertEqual(list(self.outside.glob("dream-*")), [])

    def test_a_message_in_an_unknown_kind_of_record_is_not_left_out_silently(self):
        message = {**developer("a correction"), "type": "human-turn"}
        attachment = {"type": "attachment", "timestamp": ago(4), "attachment": {"type": "steering", "prompt": "a correction", "origin": HUMAN}}
        for unknown in (message, attachment):
            with self.subTest(unknown["type"]):
                self.session("s", developer("hello"), unknown)
                self.script("dream.py", "--extract", fails=True)

    def test_a_message_that_does_not_say_who_wrote_it_is_not_left_out_silently(self):
        self.session("s", developer("hello"), record("user", text("a correction"), 4))
        self.script("dream.py", "--extract", fails=True)

    def test_a_session_that_does_not_say_where_it_ran_is_not_left_out_silently(self):
        self.session("s", developer("hello"), agent("hi"), cwd=False)
        self.script("dream.py", "--extract", fails=True)

    def test_a_session_that_is_being_written_can_be_read(self):
        self.session("s", developer("hello"))
        path = next(self.outside.glob("claude/projects/*/s.jsonl"))
        path.write_text(path.read_text() + '{"type": "assistant", "mess')
        self.assertIn("hello", self.extract()[0])


if __name__ == "__main__":
    unittest.main()
