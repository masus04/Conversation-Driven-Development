"""Finds broken links in the docs (`just check-links`).

It reports relative links and sections that don't exist, doc paths in code that don't
exist, pages missing from their directory's index, Markdown outside docs/, two ADRs with
the same number, and an AGENTS.md that has grown too long. Web addresses aren't checked:
that needs the network.
Examples of links belong in fenced code (```) or inline code: indented code is read as text.
The rules are in docs/harness/collaboration/docs.md.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from html import unescape
from posixpath import dirname
from urllib.parse import unquote

from repository import Problem, Settings, read_files, read_settings, root, run

# Every session loads AGENTS.md, so its length costs in each of them.
MAX_AGENTS_LINES = 200

# Markdown that a tool needs where it is. A project adds its own in harness.json.
OUTSIDE_DOCS = ("README.md", "AGENTS.md", "CLAUDE.md", ".claude/", ".github/")

# The links in here are the tests' own examples.
EXAMPLES = "tools/harness/tests/"


@dataclass(frozen=True, order=True)
class Finding:
    file: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.file}:{self.line}: {self.message}"


@dataclass(frozen=True)
class Link:
    """A link as written, and where in the text it starts."""

    start: int
    target: str

    @property
    def path(self) -> str:
        """The file it leads to: without the section, and without what a web server reads, as in logo.png?raw=true."""
        return re.split(r"[?#]", self.target, maxsplit=1)[0]

    @property
    def section(self) -> str:
        return unquote(self.target.partition("#")[2])


def find_problems(files: set[str], texts: dict[str, str], settings: Settings) -> list[Finding]:
    folders = folders_of(files)
    sections: dict[str, set[str]] = {}
    linked: dict[str, set[str]] = {}
    findings = []

    def problem_with(path: str | None, section: str) -> str | None:
        if path is None:
            return "outside the repository"
        if path not in files and path not in folders:
            return "no such file"
        if not section or not path.endswith(".md") or path not in texts:
            return None
        if path not in sections:
            # GitHub's own link to the start of any page.
            sections[path] = sections_of(texts[path]) | {"top"}
        return None if section in sections[path] else "no such section"

    for file, text in texts.items():
        for link in links_in(file, text):
            destination = resolve(file, link.path)
            problem = problem_with(destination, link.section)
            if problem:
                findings.append(Finding(file, text.count("\n", 0, link.start) + 1, f"{problem}: {link.target}"))
            elif destination is not None:
                linked.setdefault(file, set()).add(destination)

    lines = len(texts.get("AGENTS.md", "").rstrip().split("\n"))
    if lines > MAX_AGENTS_LINES:
        findings.append(Finding("AGENTS.md", MAX_AGENTS_LINES + 1, f"{lines} lines, at most {MAX_AGENTS_LINES}: move detail to docs/harness/"))

    allowed = OUTSIDE_DOCS + settings.markdown_outside_docs
    for file in texts:
        if not file.endswith(".md") or file == "docs/README.md" or file.startswith(EXAMPLES):
            continue
        if not file.startswith("docs/"):
            if not any(file == path or (path.endswith("/") and file.startswith(path)) for path in allowed):
                findings.append(Finding(file, 1, "documentation belongs under docs/ (exceptions: harness.json)"))
            continue
        # A directory's own index is listed in the one above it.
        folder = dirname(file)
        places = {file}
        if file.endswith("/README.md"):
            places.add(folder)
            folder = dirname(folder)
        if not places & linked.get(f"{folder}/README.md", set()):
            findings.append(Finding(file, 1, f"not in its index, {folder}/README.md"))

    # Two branches can take the same number, and Git merges both files without a conflict.
    numbered: dict[str, str] = {}
    for file in sorted(texts):
        adr = re.fullmatch(r"docs/adr/(\d{4})-[^/]+\.md", file)
        if adr and numbered.setdefault(adr[1], file) != file:
            findings.append(Finding(file, 1, f"{adr[1]} is used twice, also by {numbered[adr[1]]}"))
    return sorted(findings)


def links_in(file: str, text: str) -> list[Link]:
    """The links to follow in a file: Markdown links, or the doc paths that code names."""
    if file.startswith(EXAMPLES):
        return []
    return markdown_links(text) if file.endswith(".md") else doc_paths(text)


def markdown_links(markdown: str) -> list[Link]:
    text = blank_code(markdown)
    links = []
    for pattern in (
        # [text](target "title"), with or without <> around the target
        r"""\]\(\s*(?:<([^>\n]*)>|((?:[^\s()]|\([^\s()]*\))+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""",
        # [name]: target "title", but not a footnote, [^1]: text, nor a sentence, [Note]: some words
        r"""^ {0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(?:<([^>\n]*)>|(\S+))(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^)\n]*\)))?[ \t\r]*$""",
        # <a href="target">, <img src="target">
        r"""<[a-zA-Z][^>]*?\s(?:href|src)=(?:"([^"]*)"|'([^']*)')""",
    ):
        for match in re.finditer(pattern, text, re.MULTILINE):
            group = 1 if match[1] is not None else 2
            target = match[group]
            if target and not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//", target):
                links.append(Link(match.start(group), target))
    return links


def doc_paths(text: str) -> list[Link]:
    """Paths from the root such as those in code comments. Other names could mean any file."""
    pattern = r"(?<![\w$./-])((?:docs|\.claude)/[\w./-]*\.md|AGENTS\.md)(#[\w-]+)?(?!\w)"
    return [Link(match.start(), match[0]) for match in re.finditer(pattern, text)]


def resolve(file: str, path: str) -> str | None:
    """Where a link's path leads from a file, counted from the root; None outside the repository."""
    if not path:
        return file
    path = unquote(path)
    parts = [] if path.startswith("/") or not file.endswith(".md") else file.split("/")[:-1]
    for part in path.split("/"):
        if part == "..":
            if not parts:
                return None
            parts.pop()
        elif part not in ("", "."):
            parts.append(part)
    return "/".join(parts)


def folders_of(files: set[str]) -> set[str]:
    folders = {""}
    for file in files:
        while file := dirname(file):
            folders.add(file)
    return folders


def sections_of(markdown: str) -> set[str]:
    """The anchors GitHub gives the headings, and the ids of HTML elements."""
    # Some files start with settings, between two lines of ---. After a rule, there is an empty line.
    text = re.sub(r"\A---[ \t]*\r?\n(?=[ \t]*\S)(?:[\s\S]*?\n)?---[ \t]*(?:\r?\n|\Z)", lambda settings: blank(settings[0]), markdown)
    anchors: set[str] = set()
    text = blank_code(text, inline=False)
    defined = {name.lower() for name in re.findall(r"^ {0,3}\[(?!\^)([^\]\n]+)\]:", text, re.MULTILINE)}
    for heading in headings_of(text):
        name = anchor = anchor_of(heading, defined)
        repeat = 0
        while anchor in anchors:
            repeat += 1
            anchor = f"{name}-{repeat}"
        anchors.add(anchor)
    ids = re.finditer(r"""<[a-zA-Z][^>]*?\s(?:id|name)=["']([^"']+)["']""", blank_code(markdown))
    return anchors | {match[1] for match in ids}


def headings_of(text: str) -> list[str]:
    """The headings of a text without comments and code blocks: "# Heading", also in a quote, or a paragraph underlined with = or -."""
    headings = []
    paragraph: list[str] = []
    # In a list or a quote, up to an empty line: what follows there belongs to its last
    # paragraph, and a line of --- is a rule.
    nested = False
    for line in map(str.rstrip, text.split("\n")):
        heading = re.fullmatch(r"(?: {0,3}>)* {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?", line)
        underlined = paragraph and re.fullmatch(r" {0,3}(?:=+|-+)", line)
        if heading:
            headings.append(heading[1].strip())
        elif underlined:
            # GitHub's anchor has nothing in place of a line break.
            headings.append("".join(paragraph))
        if heading or underlined or not line or re.fullmatch(r" {0,3}([-*_])(?:[ \t]*\1){2,}", line):
            paragraph, nested = [], False
        elif re.match(r" {0,3}(?:>|(?:[-*+]|\d+[.)])(?:[ \t]|$))", line):
            paragraph, nested = [], True
        elif not nested and (paragraph or not re.match(r" {4}| {0,3}\t", line)):  # Otherwise it is indented code.
            paragraph.append(line.strip())
    return headings


def anchor_of(heading: str, defined: set[str]) -> str:
    """The anchor of a heading, on a page that defines these names for links: [name]: target."""

    def text_of(link: re.Match) -> str:
        if link["name"] is not None and (link["name"] or link["text"]).lower() not in defined:
            return link[0]
        return "" if link["image"] else link["text"]

    # Images first, since a link can hold one. They have no text, and of a link only the text counts.
    text = heading
    for start in (r"(?P<image>!)", r"(?P<image>(?!))?"):
        text = re.sub(rf"(?<!\\){start}\[(?P<text>(?:\\.|[^\]\\])*)\](?:\([^)]*\)|\[(?P<name>[^\]]*)\])", text_of, text)
    parts = re.split(r"(`[^`]*`)", text)
    for index in range(0, len(parts), 2):  # Not in inline code: there, __init__ and <T> are text.
        # Not an address in <>, nor an escaped bracket.
        parts[index] = re.sub(r"(?<!\\)</?[a-zA-Z][a-zA-Z0-9-]*(?:\s[^<>]*)?/?>", "", parts[index])
        # An address keeps its underscores.
        parts[index] = re.sub(r"(?:https?://|www\.)[^\s<>]*|(?<![\w\\])(_+)(.+?)\1(?!\w)", lambda match: match[2] or match[0], parts[index])
        parts[index] = unescape(parts[index])
    kept = (c for c in "".join(parts).lower() if c.isalpha() or c.isdecimal() or c in "_- " or unicodedata.category(c).startswith("M"))
    return "".join(kept).replace(" ", "-")


def blank(text: str) -> str:
    """Spaces instead of the text, so that positions and lines stay where they are."""
    return re.sub(r"[^\n]", " ", text)


# How a fence starts, and what can be before it in a quote or a list.
FENCE = r"`{3,}(?!.*`)|~{3,}"
BEFORE_FENCE = r"[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?"
# What ends a paragraph: an empty line, a list item, a heading, a table's first row, a rule or an underline.
NEXT_BLOCK = r"[ \t>]*(?:\r?$|(?:[-*+]|\d+[.)])[ \t]|\#{1,6}[ \t]|\|(?=.*\n[ \t>]*\|?[ \t]*:?-)|(?:=+|-+|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})[ \t\r]*$)"

# In one pass: whichever starts first hides what is inside it.
HIDDEN = re.compile(
    rf"""
    (?P<escaped>\\`)
    | <!--[\s\S]*?-->
    # A fenced block, also in a quote or a list, up to a fence at least as long, or the end
    | ^{BEFORE_FENCE}(?P<fence>{FENCE}).*\n
      (?:[\s\S]*?^[ \t>]*(?P=fence)[`~]*[ \t\r]*$|[\s\S]*)
    # A heading or a table's row: what starts in it ends in it
    | ^(?P<start>[ \t>]*(?:\#{{1,6}}[ \t]|\|))(?P<rest>.*)
    # Inline code, which ends within its paragraph, and before a fence
    | (?P<inline>(?<!`)(?P<ticks>`+)(?!`)(?:(?!\n(?:{NEXT_BLOCK}|{BEFORE_FENCE}(?:{FENCE})))[\s\S])+?(?<!`)(?P=ticks)(?!`))
    """,
    re.MULTILINE | re.VERBOSE,
)


def blank_code(markdown: str, inline: bool = True) -> str:
    """Blanks comments and code. Inline code can stay, since headings are named by it too."""

    def blanked(match: re.Match) -> str:
        if match["start"]:
            # Not even code goes on from one cell of a table to the next.
            parts = re.split(r"(?<!\\)\|", match["rest"]) if match["start"].endswith("|") else [match["rest"]]
            # The x: no other block starts in the middle of a line.
            return match["start"] + "|".join(blank_code(f"x{part}", inline)[1:] for part in parts)
        keep = match["escaped"] or (match["inline"] and not inline)
        return match[0] if keep else blank(match[0])

    return HIDDEN.sub(blanked, markdown)


def main(args: list[str]) -> None:
    if args:
        raise Problem("Usage: just check-links")
    folder = root()
    files, texts = read_files(folder)
    findings = find_problems(files, texts, read_settings(folder))
    if findings:
        raise Problem(*map(str, findings), f"links: {len(findings)} to fix.")
    print(f"links: no problems in {sum(file.endswith('.md') for file in texts)} Markdown files.")


if __name__ == "__main__":
    run(main)
