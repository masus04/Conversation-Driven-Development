"""Details of the scripts and fixed bugs, tested by whoever wrote the code.

What the docs promise is tested in the other files, by an agent that hasn't seen the code.
"""

import json
import os
import signal
import subprocess
import sys
import time
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

from dream import DEVELOPER, UnknownFormat, new_sessions, read_session, typed_text
from issues import ARCHIVE_PAGE, BOARD_PAGE, check, update
from links import find_problems, sections_of
from mutations import CAUGHT, Case, Suite, run_suite
from repository import Problem, Settings
from support import SCRIPTS, ProjectTest

NOW = datetime(2026, 3, 10, tzinfo=timezone.utc)
HUMAN = {"kind": "human"}


def record(kind, content, minute=0, **extra):
    return {"type": kind, "cwd": "/app", "timestamp": f"2026-03-01T10:{minute:02}:00.000Z", "message": {"content": content}, **extra}


def queued(prompt, **more):
    return {**record("attachment", ""), "attachment": {"type": "queued_command", "prompt": prompt, **more}}


def session(*records, id="s"):
    return read_session(id, [json.dumps(item) for item in records], NOW)


def texts(*records):
    return [message.text for message in session(*records).messages]


class Dream(unittest.TestCase):
    def test_answers_and_the_reason_for_a_refusal_are_the_developers_words(self):
        refusal = "Rejected. the user said:\nNot like this\n\nNote: use b.py"
        self.assertEqual(
            texts(
                record("user", [{"type": "tool_result", "content": "x"}], toolUseResult={"questions": [], "answers": {"Which?": "B"}, "annotations": {"Which?": {"notes": "why"}}}),
                record("user", [{"type": "tool_result", "content": refusal}], toolDenialKind="user-rejected"),
                record("user", [{"type": "tool_result", "content": [{"type": "text", "text": refusal}]}], toolDenialKind="user-rejected"),
            ),
            ["(asked: Which?)\nB\n(note: why)", *["(refused a step)\nNot like this\n\nNote: use b.py"] * 2],
        )

    def test_a_command_keeps_what_was_typed_after_it_and_a_paste_its_start(self):
        self.assertEqual(typed_text("<command-name>/dream</command-name><command-args> now </command-args>"), "/dream now")
        self.assertEqual(typed_text("<system-reminder>x</system-reminder>Look <pasted_content id='1'>abc</pasted_content id='1'>"), "Look (pasted) abc")
        two = f"<pasted_content>{'x' * 4000}</pasted_content> between <pasted_content>y</pasted_content> after"
        self.assertTrue(typed_text(two).endswith("x between (pasted) y after"))
        self.assertIn("the first 3000 of 4000 characters", typed_text(two))

    def test_a_command_that_is_only_quoted_is_text(self):
        quoted = "<command-name>/x</command-name>"
        self.assertEqual(typed_text(f"Why? <pasted_content>{quoted}</pasted_content>"), f"Why? (pasted) {quoted}")
        self.assertEqual(texts(record("user", text := "Judge this", origin=HUMAN, turnOrigin="sdk")), [text])
        for text in (f"What does {quoted} mean?", f"{quoted}\nWhat is this?", f"{quoted}, not {quoted}", f"{quoted} and <bash-stdout> is what </bash-stdout>", "<bash-input>x</bash-input> means?"):
            self.assertEqual(typed_text(text), text)
        self.assertEqual(typed_text("<command-name>/x</command-name><command-args>a </command-args> b</command-args>"), "/x a </command-args> b")

    def test_a_tag_the_developer_writes_about_hides_nothing(self):
        words = "Is <bash-stdout> dropped? Keep </bash-stdout> and <task-notification>, not </task-notification>."
        self.assertEqual(
            texts(
                record("user", words, origin=HUMAN),
                record("user", f"<local-command-caveat>x</local-command-caveat><command-name>/x</command-name><command-args>{words}</command-args>"),
                record("user", "<bash-input>grep '<bash-stdout>' a; echo '</bash-stdout>'</bash-input>"),
            ),
            [words, f"/x {words}", "! grep '<bash-stdout>' a; echo '</bash-stdout>'"],
        )
        words = "Why does <system-reminder> show, and </system-reminder> not?"
        added = "<ide_opened_file>x</ide_opened_file>"
        self.assertEqual(typed_text(f"{added}\n{words}\n{added}"), words)
        self.assertEqual(typed_text(f"{added}\n<command-name>/x</command-name><command-args>{words}</command-args>"), f"/x {words}")
        self.assertEqual(typed_text("<local-command-caveat>x</local-command-caveat><command-name>/x</command-name><command-args>y</command-args>"), "/x y")
        self.assertEqual(typed_text("<pasted_content>\n<system-reminder>\n</pasted_content> has no </system-reminder>"), "(pasted) <system-reminder> has no </system-reminder>")
        words = "<system-reminder> blocks end up in my notes."
        self.assertEqual(typed_text(f"{words}\n<system-reminder>\nx\n</system-reminder>"), words)
        pasted = "<bash-stdout>error</bash-stdout>"
        self.assertEqual(texts(record("user", pasted, origin=HUMAN), queued(pasted, origin=HUMAN)), [pasted, pasted])

    def test_a_session_with_only_a_command_is_no_unknown_format(self):
        command = "<command-message>dream</command-message>\n<command-name>/dream</command-name>\n<command-args></command-args>"
        self.assertEqual(texts(record("user", command), record("assistant", "Which sessions?")), ["Which sessions?"])

    def test_claude_codes_own_notes_are_left_out(self):
        notes = ("[Request interrupted by user]", "[Request interrupted by user]\n[Request interrupted by user for tool use]", "<bash-stdout>x</bash-stdout><bash-stderr></bash-stderr>", "<local-command-stdout>x</local-command-stdout>", "<system-reminder>\nx\n</system-reminder>\n")
        self.assertEqual(texts(record("user", "Hello", origin=HUMAN), *(record("user", [{"type": "text", "text": note}]) for note in notes)), ["Hello"])

    def test_a_message_without_an_origin_is_an_error_wherever_it_is(self):
        for unknown in (
            record("user", "<b>x</b> " * 60 + "words"),
            record("user", "<div>why does this not center?</div>"),
            record("user", "What is <command-name>?"),
            record("user", "[Request interrupted by user] is what it says. Why?"),
            record("user", [{"type": "tool_result", "content": "x"}, {"type": "text", "text": "Stop, use the other file"}]),
            queued("Stop", commandMode="prompt"),
            queued("Stop"),
        ):
            with self.assertRaisesRegex(UnknownFormat, "who wrote it"):
                session(record("user", "Hi", origin=HUMAN), unknown)

    def test_a_shell_command_is_the_developers(self):
        self.assertEqual(texts(record("user", "<bash-input>git status</bash-input>"), queued("pwd", commandMode="bash")), ["! git status", "! pwd"])

    def test_what_was_queued_in_a_session_of_claude_p_is_the_scripts(self):
        scripted, waiting = record("user", "Judge this", turnOrigin="sdk"), queued("And this", commandMode="prompt")
        self.assertEqual(texts(waiting, scripted, record("assistant", "Done")), ["Done"])
        # A script only continued this one, so the queued message may be the developer's.
        # So it may be in one that the developer took over.
        command = record("user", "<command-name>/x</command-name><command-args>y</command-args>")
        for typed in (record("user", "Hi", origin=HUMAN), command, queued("Hi", origin=HUMAN), queued("pwd", commandMode="bash")):
            if typed["type"] == "attachment":
                with self.assertRaisesRegex(UnknownFormat, "who wrote it"):
                    session(scripted, typed, waiting)
                continue
            for records in ((typed, scripted, waiting), (scripted, typed, waiting), (waiting, typed, scripted)):
                with self.assertRaisesRegex(UnknownFormat, "who wrote it"):
                    session(*records)

    def test_an_editors_check_does_not_hide_what_the_developer_wrote_after_it(self):
        check = record("user", "Operation: run\n\nCommand:\n<untrusted_data_1>ls</untrusted_data_1>", 1, origin=HUMAN)
        self.assertEqual(new_sessions([session(check)], None, NOW), [])
        self.assertEqual(len(new_sessions([session(check, record("user", "Hello", 2, origin=HUMAN))], None, NOW)), 1)

    def test_results_of_tools_on_anthropics_side_are_left_out(self):
        self.assertEqual(texts(record("user", "Hi", origin=HUMAN), record("assistant", [{"type": "server_tool_use"}, {"type": "web_search_tool_result"}])), ["Hi"])

    def test_a_session_in_which_nothing_has_an_origin_is_an_error(self):
        with self.assertRaises(UnknownFormat):
            session(record("assistant", "nobody asked"))

    def test_what_a_fork_copied_is_read_once(self):
        copy = record("user", "said once", 1, origin=HUMAN, forkedFrom={"x": 1})
        original = session(record("user", "said once", 1, origin=HUMAN))
        copies = [session(copy, record("user", "more", 2, origin=HUMAN), id=id) for id in ("b", "c")]
        self.assertEqual([len(item.messages) for item in new_sessions([*copies, original], None, NOW)], [1, 1, 1])
        self.assertEqual([len(item.messages) for item in new_sessions(copies, None, NOW)], [2, 1])
        self.assertEqual(copies[0].messages[0].speaker, DEVELOPER)


def problems(page, others=(), **more):
    pages = {"docs/README.md": "[A](a.md)", "docs/a.md": page, **more}
    return [str(finding) for finding in find_problems(set(pages) | set(others), pages, Settings("APP"))]


class Links(unittest.TestCase):
    def test_a_backtick_in_a_comment_hides_nothing_after_it(self):
        for before, after in (("<!-- a ` -->", "`x`"), ("<!--\n```\n-->", ""), ("a \\` b", "`c`")):
            line = before.count("\n") + 2
            self.assertEqual(problems(f"{before}\n[x](gone.md)\n{after}"), [f"docs/a.md:{line}: no such file: gone.md"], before)

    def test_what_only_looks_like_a_link_is_none(self):
        for text in ("Text[^1].\n\n[^1]: See the notes.", "[Note]: agreed with the team", "```\n[x](gone.md)", "<!-- [x](gone.md) -->"):
            self.assertEqual(problems(text), [], text)
        self.assertEqual(problems('[r]: gone.md "Title"'), ["docs/a.md:1: no such file: gone.md"])

    def test_a_stray_backtick_before_a_code_block_hides_nothing_after_the_block(self):
        self.assertEqual(problems("A ` alone\n```\n[a](gone.md) `\n```\n[b](gone.md)"), ["docs/a.md:5: no such file: gone.md"])

    def test_a_stray_backtick_hides_nothing_in_the_next_block(self):
        link = "[x](gone.md) and `code`"
        for page in (f"it`s\n\n{link}", f"# It`s\n{link}", f"it`s\n# {link}", f"it`s\n---\n{link}", f"- it`s\n- {link}", f"| it`s |\n| {link} |", f"| it`s | {link} |", f"> it`s\n>\n> {link}"):
            self.assertEqual(len(problems(page)), 1, page)
        self.assertEqual(problems("Code `over\n[x](gone.md) two` lines\n\n| `[x](gone.md)` |"), [])
        # A line of a paragraph that starts like a table's row
        self.assertEqual(len(problems("Run `git log\n| sort -u`, see [the list](gone.md), then `x`.")), 1)

    def test_what_github_understands_is_no_broken_link(self):
        self.assertEqual(problems("![x](../logo.png?raw=true) [line](../justfile?plain=1#L3) [up](#top)", others=["logo.png", "justfile"]), [])

    def test_a_link_out_of_the_repository_is_broken_even_if_the_rest_of_it_exists(self):
        self.assertEqual(problems("[x](../../justfile)", others=["justfile"]), ["docs/a.md:1: outside the repository: ../../justfile"])

    def test_only_the_projects_own_readme_may_be_outside_docs(self):
        self.assertEqual(problems("", **{"README.md": "", "src/README.md": ""}), ["src/README.md:1: documentation belongs under docs/ (exceptions: harness.json)"])

    def test_two_adrs_with_the_same_number_are_reported(self):
        adrs = {"docs/README.md": "[A](a.md) [ADRs](adr/README.md)", "docs/adr/README.md": "[1](0001-a.md) [2](0002-b.md) [2](0002-c.md)"}
        adrs.update({f"docs/adr/{name}.md": "" for name in ("0001-a", "0002-b", "0002-c")})
        self.assertEqual(problems("", **adrs), ["docs/adr/0002-c.md:1: 0002 is used twice, also by docs/adr/0002-b.md"])

    def test_sections_are_named_as_on_github(self):
        text = "# What's *new*, in `code`?\n## Same\n## Same\n## A [link](x.md) & more ##\n## Über snake_case\n```\n# not one\n```\n<a id=\"own\"></a>\n\nUnderlined\n===\n### The <kbd>x</kbd> key of `List<T>`\n## `__init__` and __bold__\n\n> ## In a quote"
        self.assertEqual(
            sections_of(text),
            {"whats-new-in-code", "same", "same-1", "a-link--more", "über-snake_case", "own", "underlined", "the-x-key-of-listt", "__init__-and-bold", "in-a-quote"},
        )

    def test_addresses_and_escaped_brackets_in_a_heading_stay(self):
        self.assertEqual(sections_of("# A\n# A\n# A"), {"a", "a-1", "a-2"})
        self.assertEqual(sections_of("# The \\_x\\_ in m²"), {"the-_x_-in-m"})
        text = '# <img src="https://e.com/_l_.svg"> Setup\n# <a href="https://e.com">Tool</a> setup\n# _See https://e.com for more_\n# A &amp; B'
        self.assertEqual(sections_of(text), {"-setup", "tool-setup", "see-httpsecom-for-more", "a--b"})
        self.assertEqual(sections_of("# [![CI](https://a.b)](https://c.d) App\n# [Text][Ref]\n# m[i][j]\n\n[ref]: https://a.b"), {"-app", "text", "mij"})
        text = "# Array \\[x\\](y)\n# https://e.com/_x_\n# See <https://x.y/z>\n# An \\<b\\> tag"
        self.assertEqual(sections_of(text), {"array-xy", "httpsecom_x_", "see-httpsxyz", "an-b-tag"})

    def test_a_line_of_dashes_makes_a_heading_only_of_a_paragraph(self):
        self.assertEqual(sections_of("---\ntitle: x\n---\n\n- item\ngoes on\n---\n\n> quote\n---\n\n---\n---\n"), set())
        self.assertEqual(sections_of("    code\n---\n"), set())
        self.assertEqual(sections_of("---\n\n# Welcome\n\n---\n"), {"welcome"})
        self.assertEqual(sections_of("---\r\ntitle: x\r\n---\r\nTwo\r\nlines\r\n---\r\n"), {"twolines"})


class Issues(unittest.TestCase):
    def pages(self, **issues):
        def text(path, lines):
            return f"# {Path(path).name[:8]}: T\n\n{lines}\n"

        pages = {BOARD_PAGE: "<!-- board: x -->\n<!-- /board -->\n", ARCHIVE_PAGE: "<!-- archive: x -->\n<!-- /archive -->\n", "docs/x.md": ""}
        return {**pages, **{path: text(path, lines) for path, lines in issues.items()}}

    def updated(self, pages):
        return update(set(pages), pages, date(2026, 3, 10), "APP")[0]

    def test_links_written_before_a_move_on_another_branch_are_healed(self):
        after = self.updated(self.pages(**{
            "docs/issues/archive/APP-0001-a.md": "- **Status**: Done\n- **Closed**: 2026-01-02\n[x](../x.md)",
            "docs/issues/APP-0002-b.md": "- **Status**: Open\n[a](APP-0001-a.md), [again](APP-0001-a.md), [gone](nowhere.md)",
        }))
        self.assertIn("[x](../../x.md)", after["docs/issues/archive/APP-0001-a.md"])
        self.assertIn("[a](archive/APP-0001-a.md), [again](archive/APP-0001-a.md), [gone](nowhere.md)", after["docs/issues/APP-0002-b.md"])

    def test_a_link_is_not_pointed_at_another_issue_with_the_same_number(self):
        # APP-0002-b.md was renumbered to 3, because another branch had taken its number.
        after = self.updated({**self.pages(**{
            "docs/issues/APP-0002-other.md": "- **Status**: Open",
            "docs/issues/APP-0003-b.md": "- **Status**: Open",
        }), "docs/x.md": "[b](issues/APP-0002-b.md)", "a.py": "# docs/issues/APP-0002-b.md"})
        self.assertEqual((after["docs/x.md"], after["a.py"]), ("[b](issues/APP-0002-b.md)", "# docs/issues/APP-0002-b.md"))
        found = [str(finding) for finding in find_problems(set(after), after, Settings("APP"))]
        self.assertIn("docs/x.md:1: no such file: issues/APP-0002-b.md", found)
        self.assertIn("a.py:1: no such file: docs/issues/APP-0002-b.md", found)

    def test_the_check_fails_on_a_stale_archive(self):
        pages = self.pages(**{"docs/issues/APP-0001-a.md": "- **Status**: Done\n- **Closed**: 2026-01-02"})
        after = self.updated(pages)
        check(after, "APP")
        with self.assertRaisesRegex(Problem, "archive/README.md doesn't match"):
            check({**after, ARCHIVE_PAGE: pages[ARCHIVE_PAGE]}, "APP")

    def test_the_board_links_to_a_file_with_any_name(self):
        after = self.updated(self.pages(**{"docs/issues/APP-0001-c#-and more.md": "- **Status**: Open"}))
        self.assertIn("(APP-0001-c%23-and%20more.md)", after[BOARD_PAGE])

    def test_the_board_has_the_line_ends_of_most_of_its_page(self):
        board = "<!-- board: x -->\r\nold\r\nold\r\n<!-- /board -->"
        after = self.updated({**self.pages(), BOARD_PAGE: f"# Issues\n\nOne line\r\n\n{board}\n"})
        self.assertEqual(after[BOARD_PAGE].count("\r\n"), 1)
        page = "# Issues\r\n<!-- board: x -->\n" + "old\n" * 9 + "<!-- /board -->\r\n"
        after = self.updated({**self.pages(), BOARD_PAGE: page})
        self.assertNotRegex(after[BOARD_PAGE], r"[^\r]\n")

    def test_a_page_without_its_markers_is_named(self):
        with self.assertRaisesRegex(Problem, "archive/README.md: the lines"):
            self.updated({**self.pages(), ARCHIVE_PAGE: "# Archive\n"})


class Files(ProjectTest):
    def test_deleted_files_linked_ones_and_a_submodules_are_told_apart(self):
        library = self.outside / "library"
        self.git("init", "-q", str(library), cwd=self.outside)
        self.write("notes.md", "[x](gone.md)", folder=library)
        self.commit("start", folder=library)
        self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(library), "vendor/library")
        self.write("docs/README.md", "[A](a.md) [library](../vendor/library/notes.md)")
        self.write("docs/a.md", "")
        self.write("AGENTS.md", "[a](docs/a.md)")
        (self.main / ".github").mkdir()
        (self.main / ".github/copilot-instructions.md").symlink_to("../AGENTS.md")
        self.commit("start")
        self.script("links.py")
        (self.main / "docs/a.md").unlink()
        self.assertIn("docs/README.md:1: no such file: a.md", self.script("links.py", fails=True))

    def test_a_submodule_in_a_submodule_has_its_files(self):
        for name, inner in (("inner", None), ("middle", "inner")):
            self.git("init", "-q", str(self.outside / name), cwd=self.outside)
            self.write("x.txt", "x", folder=self.outside / name)
            if inner:
                self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(self.outside / inner), inner, cwd=self.outside / name)
            self.commit("start", folder=self.outside / name)
        self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(self.outside / "middle"), "middle")
        self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "update", "--init", "--recursive")
        self.write("docs/README.md", "[x](../middle/inner/x.txt)")
        self.script("links.py")

    def test_a_page_it_cannot_read_and_wrong_settings_are_errors(self):
        self.write("docs/README.md", "caf\u00e9".encode("latin-1"))
        self.assertIn("docs/README.md isn't UTF-8", self.script("links.py", fails=True))
        self.write("docs/README.md", "")
        for settings in ("{", "{}", '{"issuePrefix": "app"}', '{"issuePrefix": "APP", "mainBranch": ["x"]}', '{"issuePrefix": "APP", "mutationSuites": "x"}'):
            self.write("harness.json", settings)
            self.assertIn("harness.json", self.script("links.py", fails=True), settings)

    def test_windows_line_ends_stay(self):
        self.write("docs/README.md", "[Issues](issues/README.md)\r\n[done](issues/APP-0001-a.md)\r\n")
        self.write(BOARD_PAGE, "[Archive](archive/README.md)\r\n<!-- board: x -->\r\n<!-- /board -->\r\n")
        self.write(ARCHIVE_PAGE, "<!-- archive: x -->\r\n<!-- /archive -->\r\n")
        self.write("docs/issues/APP-0001-a.md", "# APP-0001: T\r\n\r\n- **Status**: Done\r\n- **Closed**: 2026-01-02\r\n")
        self.script("issues.py")
        self.script("issues.py", "--check")
        self.assertEqual((self.main / "docs/README.md").read_bytes(), b"[Issues](issues/README.md)\r\n[done](issues/archive/APP-0001-a.md)\r\n")
        self.assertNotRegex((self.main / BOARD_PAGE).read_bytes(), rb"[^\r]\n")


class ShowBranch(ProjectTest):
    def setUp(self):
        super().setUp()
        self.worktree = self.main / ".claude/worktrees/APP-0028-fix"
        self.write(".gitignore", ".claude/\n")
        self.write("app.txt", "main")
        self.commit("start")
        self.git("worktree", "add", "-q", "-b", "APP-0028-fix", str(self.worktree))
        self.work("the fix", 1)

    def work(self, name, day):
        """A commit in the worktree, at a fixed time: the order of the branches depends on it."""
        self.env["GIT_COMMITTER_DATE"] = f"2030-01-{day:02}T10:00:00Z"
        self.write("app.txt", name, folder=self.worktree)
        self.commit(name, folder=self.worktree)

    def show(self, *args, fails=False):
        return self.script("show_branch.py", *args, fails=fails, cwd=self.worktree if self.worktree.exists() else None)

    def test_an_amended_commit_or_one_that_only_a_stash_has_is_not_left_behind(self):
        self.show("28")
        self.git("commit", "-q", "--amend", "-m", "amended here")
        self.assertIn("no branch has", self.show("main", fails=True))
        self.write("app.txt", "changed")
        self.git("stash")
        self.assertIn("no branch has", self.show("main", fails=True))

    def test_a_branch_deleted_while_it_was_shown_can_be_left(self):
        self.show("28")
        self.git("worktree", "remove", str(self.worktree))
        self.git("branch", "-D", "APP-0028-fix")
        self.show("main")
        self.assertEqual(self.git("branch", "--show-current"), "main")

    def test_the_main_checkouts_changes_count_not_the_worktrees(self):
        self.write("app.txt", "half-finished", folder=self.worktree)
        self.show("28")
        self.write("app.txt", "mine")
        self.assertIn("app.txt", self.show("main", fails=True))

    def test_a_branch_with_another_commit_of_a_submodule_can_be_left(self):
        library = self.outside / "library"
        self.git("init", "-q", str(library), cwd=self.outside)
        self.write("x.txt", "1", folder=library)
        self.commit("one", folder=library)
        self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(library), "library")
        self.commit("with a library")
        self.write("x.txt", "2", folder=library)
        self.commit("two", folder=library)
        newer = self.git("rev-parse", "HEAD", cwd=library)
        self.git("switch", "-q", "-c", "APP-0031-newer-library")
        self.git("update-index", "--cacheinfo", f"160000,{newer},library")
        self.git("commit", "-q", "-m", "newer library")
        self.git("switch", "-q", "main")
        self.git("config", "submodule.recurse", "true")
        # A commit made there, on no branch, has to stay.
        self.write("mine.txt", "mine", folder=self.main / "library")
        self.commit("mine", folder=self.main / "library")
        self.assertIn("git submodule update", self.show("31"))
        self.show("main")
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertTrue((self.main / "library/mine.txt").exists())

    def test_a_new_file_that_no_branch_has_is_no_obstacle(self):
        self.write("notes.txt", "mine")
        self.show("28")
        self.show("main")
        self.assertEqual((self.main / "notes.txt").read_text(), "mine")

    def test_the_local_branch_is_shown_and_it_says_when_origin_is_ahead(self):
        self.git("init", "-q", "--bare", str(self.outside / "origin.git"))
        self.git("remote", "add", "origin", str(self.outside / "origin.git"))
        self.git("push", "-q", "origin", "APP-0028-fix")
        self.work("not pushed", 2)
        self.show("28")
        self.assertEqual((self.main / "app.txt").read_text(), "not pushed")
        self.git("push", "-q", "origin", "APP-0028-fix")
        self.git("reset", "-q", "--hard", "HEAD~1", cwd=self.worktree)
        self.assertIn("Origin's APP-0028-fix is ahead of this one by 1.", self.show("28"))

    def test_the_main_branch_can_have_another_name(self):
        settings = '{"issuePrefix": "APP", "mainBranch": "trunk"}'
        self.write("harness.json", settings)
        self.git("branch", "-m", "main", "trunk")
        self.commit("renamed")
        self.write("harness.json", settings, self.worktree)
        self.commit("renamed", self.worktree)
        self.show("28")
        self.show("trunk")
        self.assertEqual(self.git("branch", "--show-current"), "trunk")


class Mutations(ProjectTest):
    def setUp(self):
        super().setUp()
        self.write("app.py", "answer = 42\n")
        self.write("check.py", "import app, sys\nsys.exit(app.answer != 42)\n")
        self.write("harness.json", '{"issuePrefix": "APP", "mutationSuites": ["cases.json"]}')

    def suite(self, **values):
        cases = [{"name": "wrong", "file": "app.py", "find": "42", "replace": "43"}]
        self.write("cases.json", json.dumps({"command": [sys.executable, "-B", "check.py"], "cases": cases, **values}))

    def test_a_hang_is_caught(self):
        hangs = Case("never ends", "app.py", "answer = 42", "import time; time.sleep(30)")
        suite = Suite("cases.json", [sys.executable, "-B", "check.py"], None, 1, [hangs])
        self.assertEqual(run_suite(self.main, {"app.py", "check.py"}, suite, [hangs], patience=0.5), {hangs: CAUGHT})

    def test_when_it_is_stopped_nothing_goes_on_running(self):
        note = self.outside / "pid"
        self.suite(cases=[{"name": "hangs", "file": "app.py", "find": "answer = 42", "replace": f"import os\nopen({str(note)!r}, 'w').write(str(os.getpid()))\nimport time; time.sleep(30)"}])
        run = subprocess.Popen([sys.executable, "-B", str(SCRIPTS / "mutations.py")], cwd=self.main, env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(run.kill)
        until = time.monotonic() + 15
        while not (note.exists() and note.read_text()):
            self.assertLess(time.monotonic(), until)
            time.sleep(0.05)
        for _ in range(3):  # `timeout` and `just` can each pass it on.
            run.send_signal(signal.SIGTERM)
            time.sleep(0.01)
        run.wait(5)
        with self.assertRaises(ProcessLookupError):
            os.kill(int(note.read_text()), 0)
        self.assertEqual(list(self.outside.glob("mutations-*")), [])

    def test_what_the_tests_started_ends_with_them(self):
        note = self.outside / "pid"
        self.write("check.py", f"import app, subprocess, sys\nopen({str(note)!r}, 'a').write(str(subprocess.Popen(['sleep', '10']).pid) + '\\n')\nsys.exit(app.answer != 42)\n")
        self.suite()
        self.script("mutations.py")
        servers = [int(line) for line in note.read_text().split()]
        self.assertEqual(len(servers), 2)
        # A process that was stopped can take a moment to go.
        until = time.monotonic() + 3
        while [pid for pid in servers if self.runs(pid)] and time.monotonic() < until:
            time.sleep(0.05)
        self.assertEqual([pid for pid in servers if self.runs(pid)], [])

    def runs(self, pid):
        state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        return bool(state) and not state.startswith("Z")

    def test_a_miss_in_any_suite_counts(self):
        self.suite(command=["true"])
        (self.main / "cases.json").rename(self.main / "first.json")
        self.suite()
        self.write("harness.json", '{"issuePrefix": "APP", "mutationSuites": ["first.json", "cases.json"]}')
        self.assertIn("missed 1 of 2", self.script("mutations.py", fails=True))

    def test_in_a_git_hook_it_leaves_the_repository_alone(self):
        self.suite()
        self.commit("start")
        worktree = self.outside / "worktree"
        self.git("worktree", "add", "-q", "-b", "other", str(worktree))
        before = (self.main / ".git/config").read_text()
        self.env["GIT_DIR"] = self.git("rev-parse", "--absolute-git-dir", cwd=worktree)
        self.script("mutations.py", cwd=worktree)
        self.assertEqual((self.main / ".git/config").read_text(), before)

    def test_a_submodule_and_empty_folders_are_there_in_every_run(self):
        library = self.outside / "library"
        self.git("init", "-q", str(library), cwd=self.outside)
        self.write("x.txt", "x", folder=library)
        self.commit("start", folder=library)
        self.git("-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(library), "vendor/library")
        self.write("check.py", "import os\nassert os.path.exists('vendor/library/x.txt') and os.path.isdir('empty')\n")
        self.suite(prepare=[sys.executable, "-c", "import os; os.mkdir('empty')"], cases=[{"name": f"unseen {number}", "file": "app.py", "find": "42", "replace": str(number)} for number in range(2)])
        self.assertIn("missed 2 of 2", self.script("mutations.py", fails=True))

    def test_nothing_that_a_run_changes_reaches_the_next(self):
        """Also what Git doesn't see: its own folder, repositories in the copy, ignored files and folders without rights."""
        self.write(".gitignore", "cache/\n")
        prepare = "mkdir -p vendor cache closed && chmod 555 closed && git init -q vendor && echo 1 > vendor/x && echo 1 > cache/x"
        check = "test ! -w closed && test ! -e left && test ! -e locked && test -z \"$(git config my.left)\" && test $(cat vendor/x cache/x | tr -d '\\n') = 11 || exit 1; " \
            "echo 2 | tee vendor/x cache/x > left; git config my.left 1; mkdir locked; touch locked/x; chmod 555 locked"
        cases = [{"name": f"unseen {number}", "file": "app.py", "find": "42", "replace": str(number)} for number in range(3)]
        self.suite(prepare=["sh", "-c", prepare], command=["sh", "-c", check], cases=cases)
        self.assertIn("missed 3 of 3", self.script("mutations.py", fails=True))

    def test_mistakes_in_a_suite_are_named(self):
        self.write(".gitignore", "made.py\n")
        self.write("made.py", "42")
        self.write("latin.py", "# caf\u00e9 42".encode("latin-1"))
        (self.main / "link.py").symlink_to(self.main / "app.py")
        for values, message in (
            ({"command": "just test"}, '"command" should be a list'),
            ({"prepare": "just setup"}, '"prepare" should be a list'),
            ({"cases": [{"name": "x", "file": "made.py", "find": "42", "replace": "43"}]}, "Git ignores made.py"),
            ({"cases": [{"name": "x", "file": "link.py", "find": "42", "replace": "43"}]}, "is a link"),
            ({"cases": [{"name": "x", "file": "latin.py", "find": "42", "replace": "43"}]}, "isn't UTF-8"),
            ({"cases": [{"name": "x", "file": "app.py", "find": "42", "replace": "42"}]}, "changes nothing"),
        ):
            self.suite(**values)
            self.assertIn(message, self.script("mutations.py", fails=True))
        self.write("harness.json", '{"issuePrefix": "APP"}')
        self.assertIn("lists no suite", self.script("mutations.py", fails=True))


if __name__ == "__main__":
    unittest.main()
