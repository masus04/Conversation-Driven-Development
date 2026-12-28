"""Writes the issue board and the archive's index from the issue files (`just issues`).

It moves issues closed at least a week ago to the archive and reopened ones back, and
points every link at the place an issue is in now. With --check it changes nothing, and
fails when the board or the index doesn't match. The rules are in docs/issues/README.md.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import date
from posixpath import basename, dirname, relpath
from urllib.parse import quote

from links import find_problems, folders_of, links_in, resolve
from repository import Problem, read_files, read_settings, root, run

OPEN = "docs/issues"
ARCHIVE = "docs/issues/archive"
BOARD_PAGE = f"{OPEN}/README.md"
ARCHIVE_PAGE = f"{ARCHIVE}/README.md"
DAYS_ON_BOARD = 7
STATUSES = ("Open", "In progress", "Done", "Dropped")


@dataclass(frozen=True)
class Issue:
    path: str
    id: str
    title: str
    status: str
    closed: date | None

    @property
    def is_closed(self) -> bool:
        return self.status in ("Done", "Dropped")

    @property
    def archived(self) -> bool:
        return self.path.startswith(f"{ARCHIVE}/")

    @property
    def card(self) -> str:
        link = f"[{self.id}]({quote(self.path.rsplit('/', 1)[-1])}) {self.title}"
        return f"- ~~{link}~~ _(dropped)_" if self.status == "Dropped" else f"- {link}"


def id_of(path: str, prefix: str) -> str | None:
    """The ID of the issue whose file this is."""
    match = re.fullmatch(rf"{OPEN}/(?:archive/)?({prefix}-\d{{4}})-[^/]+\.md", path)
    return match and match[1]


def read_issues(texts: dict[str, str], prefix: str) -> list[Issue]:
    """The issues, sorted by ID. Raises every problem in their files at once."""
    issues: list[Issue] = []
    problems = []
    for path in sorted(texts):
        if dirname(path) not in (OPEN, ARCHIVE) or path in (BOARD_PAGE, ARCHIVE_PAGE, f"{OPEN}/backlog.md") or not path.endswith(".md"):
            continue
        id = id_of(path, prefix)
        if id is None:
            problems.append(f"{path}: an issue's name should be {prefix}-NNNN-short-title.md")
            continue
        head = re.split(r"^## ", texts[path], maxsplit=1, flags=re.MULTILINE)[0]

        def value(name: str) -> str | None:
            line = re.search(rf"^- \*\*{name}\*\*:[ \t]*(.*?)[ \t\r]*$", head, re.MULTILINE)
            return line and line[1]

        title = re.search(rf"^# {id}: (.+?)[ \t\r]*$", head, re.MULTILINE)
        status, closed_text = value("Status"), value("Closed")
        closed = parse_day(closed_text)
        own = []
        if not title:
            own.append(f'no title "# {id}: ..."')
        if status not in STATUSES:
            own.append(f'status "{status or ""}" should be one of: {", ".join(STATUSES)}')
        elif closed_text is not None and closed is None:
            own.append(f'"{closed_text}" isn\'t a date: write "- **Closed**: YYYY-MM-DD"')
        elif (status in ("Done", "Dropped")) != (closed is not None):
            own.append(f'{status}, but it has a "Closed" date' if closed else f'{status}, but no line "- **Closed**: YYYY-MM-DD"')
        if own:
            problems += [f"{path}: {problem}" for problem in own]
        else:
            issues.append(Issue(path, id, title[1], status, closed))
    issues.sort(key=lambda issue: (issue.id, issue.path))
    for first, second in zip(issues, issues[1:]):
        if first.id == second.id:
            problems.append(f"{first.id} is used twice: {first.path} and {second.path}")
    if problems:
        raise Problem(*problems, f"issues: {len(problems)} to fix by hand, nothing was changed.")
    return issues


def parse_day(text: str | None) -> date | None:
    if not text or not re.fullmatch(r"\d{4}-\d\d-\d\d", text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def check(texts: dict[str, str], prefix: str) -> None:
    """Fails when the board or the archive doesn't match the issue files.

    An issue that is due for the archive is fine: a check that depends on the day would
    fail on branches that have nothing to do with it.
    """
    issues = read_issues(texts, prefix)
    stale = [f"{issue.path} is archived, but {issue.status.lower()}" for issue in issues if issue.archived and not issue.is_closed]
    stale += [f"{path} doesn't match the issue files" for path, text in pages(issues, texts).items() if texts[path] != text]
    if stale:
        raise Problem(*stale, "issues: run `just issues`.")


def update(files: set[str], texts: dict[str, str], today: date, prefix: str) -> tuple[dict[str, str], dict[str, str]]:
    """The text files as they should be, by their new paths, and the issue files that move."""
    moves = {}
    issues = []
    for issue in read_issues(texts, prefix):
        due = issue.is_closed and (today - issue.closed).days >= DAYS_ON_BOARD
        path = f"{ARCHIVE if due else OPEN}/{issue.path.rsplit('/', 1)[-1]}"
        if path != issue.path:
            moves[issue.path] = path
        issues.append(replace(issue, path=path))

    places = {basename(issue.path): issue.path for issue in issues}
    existing = files | folders_of(files)
    updated = {}
    for path, text in texts.items():
        new_path = moves.get(path, path)
        updated[new_path] = point_links(text, path, new_path, places, existing, prefix)
    updated.update(pages(issues, updated))
    return updated, moves


def point_links(text: str, old: str, new: str, places: dict[str, str], existing: set[str], prefix: str) -> str:
    """The text of a file that moves from old to new, with its links leading to the same places.

    An issue is found by its file's name, whichever of the two folders the link says. Not by
    its number: when two branches took the same one, that would be the wrong issue.
    """
    for link in sorted(links_in(old, text), key=lambda link: -link.start):
        path = link.path
        destination = resolve(old, path)
        if not path or destination is None:
            continue
        if destination not in existing and id_of(old, prefix):
            # Written on another branch, for the place this issue had before it moved.
            before = OPEN if dirname(old) == ARCHIVE else ARCHIVE
            elsewhere = resolve(f"{before}/issue.md", path)
            destination = elsewhere if elsewhere in existing else destination
        if dirname(destination) in (OPEN, ARCHIVE):
            destination = places.get(basename(destination), destination)
        if resolve(new, path) == destination:
            continue
        if path.startswith("/"):
            written = f"/{destination}"
        elif new.endswith(".md"):
            written = relpath(destination or ".", dirname(new) or ".")
        else:
            written = destination
        written = quote(written) if "%" in path else written
        text = text[: link.start] + written + ("/" if path.endswith("/") else "") + text[link.start + len(path) :]
    return text


def pages(issues: list[Issue], texts: dict[str, str]) -> dict[str, str]:
    """The page with the board and the archive's index, written from the issues.

    It is Markdown as Prettier writes it, so a project can format its docs with that.
    """

    def column(*statuses: str) -> str:
        cards = "".join(f"{issue.card}\n" for issue in issues if not issue.archived and issue.status in statuses)
        # The blank lines make GitHub render the list inside the table.
        return f"<td>\n\n{cards}\n</td>\n" if cards else "<td>\n\n</td>\n"

    board = (
        "<table>\n<tr><th>Open</th><th>In progress</th><th>Done</th></tr>\n"
        f'<tr valign="top">\n{column("Open")}{column("In progress")}{column("Done", "Dropped")}</tr>\n</table>\n'
    )
    archive = "".join(f"{issue.card}, closed {issue.closed}\n" for issue in issues if issue.archived)
    archive = f"\n{archive}\n" if archive else "\n"
    return {BOARD_PAGE: with_block(texts, BOARD_PAGE, "board", board), ARCHIVE_PAGE: with_block(texts, ARCHIVE_PAGE, "archive", archive)}


def with_block(texts: dict[str, str], path: str, name: str, content: str) -> str:
    text = texts.get(path, "")
    block = re.search(rf"(<!-- {name}: [^\n]*-->)\r?\n[\s\S]*?(<!-- /{name} -->)", text)
    if not block:
        raise Problem(f'{path}: the lines "<!-- {name}: ... -->" and "<!-- /{name} -->" around the list are missing.')
    # As most of the page has them around the block: a checkout on Windows can have other line ends.
    around = text[: block.start()] + text[block.end() :]
    end = "\r\n" if around.count("\r\n") * 2 > around.count("\n") else "\n"
    return text[: block.end(1)] + f"\n{content}".replace("\n", end) + text[block.start(2) :]


def main(args: list[str]) -> None:
    if args not in ([], ["--check"]):
        raise Problem("Usage: just issues [--check]")
    folder = root()
    settings = read_settings(folder)
    files, texts = read_files(folder)
    if args:
        check(texts, settings.issue_prefix)
        print("issues: the board and the archive match the issue files.")
        return

    updated, moves = update(files, texts, date.today(), settings.issue_prefix)
    old_paths = {new: old for old, new in moves.items()}
    written = [path for path, text in updated.items() if path in old_paths or texts.get(path) != text]
    for path in written:
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_bytes(updated[path].encode("utf-8"))
    for old, new in moves.items():
        (folder / old).unlink()
        print(f"{old} -> {new}")
    print(f"issues: {len(written)} files written, {len(moves)} of them moved." if written else "issues: nothing to change.")

    findings = find_problems((files - set(moves)) | set(updated), updated, settings)
    if findings:
        raise Problem(*map(str, findings), f"issues: done, but {len(findings)} links or pages are left to fix by hand.")


if __name__ == "__main__":
    run(main)
