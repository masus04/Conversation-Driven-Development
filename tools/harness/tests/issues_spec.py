import re
import unittest
from datetime import date, timedelta

from support import ProjectTest

ISSUES = "docs/issues/"


def days_ago(days):
    return (date.today() - timedelta(days=days)).isoformat()


def issue(number, status, closed=None, body="Text."):
    closed = f"- **Closed**: {closed}\n" if closed else ""
    return f"# APP-{number:04}: Issue {number}\n\n- **Status**: {status}\n- **Created**: 2026-01-01\n{closed}\n## What\n\n{body}\n"


class IssuesTest(ProjectTest):
    def setUp(self):
        super().setUp()
        self.write("docs/README.md", "# Docs\n\n- [Issues](issues/README.md)\n")
        self.write(ISSUES + "README.md", "# Issues\n\nBefore, and the [archive](archive/README.md).\n\n<!-- board: x -->\n<!-- /board -->\n\nAfter.\n")
        self.write(ISSUES + "archive/README.md", "# Archive\n\n<!-- archive: x -->\n<!-- /archive -->\n")

    def read(self, path):
        return (self.main / path).read_text()

    def files(self):
        return {path: path.read_bytes() for path in self.main.rglob("*") if path.is_file() and ".git" not in path.parts}

    def columns(self):
        """The numbers of the issues in each column of the board."""
        cells = re.findall(r"<td>(.*?)</td>", self.read(ISSUES + "README.md"), re.DOTALL)
        return [re.findall(r"\]\(APP-0*(\d+)", cell) for cell in cells]

    def test_each_issue_is_in_the_column_of_its_status(self):
        example = "```\n- **Status**: Done\n- **Closed**: 2020-01-01\n```"
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Open", body=example))
        self.write(ISSUES + "APP-0002-a.md", issue(2, "In progress"))
        self.write(ISSUES + "APP-0003-a.md", issue(3, "Done", days_ago(1)))
        self.write(ISSUES + "APP-0004-a.md", issue(4, "Dropped", days_ago(1)))
        self.script("issues.py")
        self.assertEqual(self.columns(), [["1"], ["2"], ["3", "4"]])
        self.assertRegex(self.read(ISSUES + "README.md"), r"APP-0004.*dropped")

    def test_an_issue_is_archived_seven_days_after_it_was_closed(self):
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(6)))
        self.write(ISSUES + "APP-0002-a.md", issue(2, "Done", days_ago(7)))
        self.write(ISSUES + "APP-0003-a.md", issue(3, "Dropped", days_ago(7)))
        self.script("issues.py")
        self.assertEqual(self.columns(), [[], [], ["1"]])
        for name in ("APP-0002-a.md", "APP-0003-a.md"):
            self.assertIn(name, self.read(ISSUES + "archive/README.md"))
            self.assertTrue((self.main / ISSUES / "archive" / name).exists())
            self.assertFalse((self.main / ISSUES / name).exists())

    def test_a_reopened_issue_comes_back_from_the_archive(self):
        self.write(ISSUES + "archive/APP-0001-a.md", issue(1, "In progress", body="[Index](README.md)"))
        self.write("src/a.py", "# docs/issues/archive/APP-0001-a.md\n")
        self.script("issues.py")
        self.assertEqual(self.read("src/a.py"), "# docs/issues/APP-0001-a.md\n")
        self.assertEqual(self.columns(), [[], ["1"], []])
        self.assertIn("[Index](archive/README.md)", self.read(ISSUES + "APP-0001-a.md"))
        self.assertNotIn("APP-0001", self.read(ISSUES + "archive/README.md"))

    def test_links_to_and_from_a_moved_issue_keep_working(self):
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(9), "[Two](APP-0002-b.md#what), [docs][d]\n\n[d]: ../README.md"))
        self.write(ISSUES + "APP-0002-b.md", issue(2, "Open", body='[One](APP-0001-a.md#what "title"), <a href="APP-0001-a.md">one</a>'))
        self.write("AGENTS.md", "[One](docs/issues/APP-0001-a.md)\n")
        self.write("src/a.py", "# Why: docs/issues/APP-0001-a.md\n")
        self.script("issues.py")
        self.script("links.py")
        self.assertIn("[Two](../APP-0002-b.md#what)", self.read(ISSUES + "archive/APP-0001-a.md"))
        self.assertIn('(archive/APP-0001-a.md#what "title")', self.read(ISSUES + "APP-0002-b.md"))
        self.assertIn("docs/issues/archive/APP-0001-a.md", self.read("src/a.py"))

    def test_examples_of_links_stay_as_they_are_when_an_issue_moves(self):
        example = "`[One](APP-0001-a.md)`\n\n```\n[One](APP-0001-a.md)\n```"
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(9)))
        self.write(ISSUES + "APP-0002-b.md", issue(2, "Open", body=example))
        self.script("issues.py")
        self.assertIn(example, self.read(ISSUES + "APP-0002-b.md"))

    def test_the_text_around_the_board_stays_and_a_second_run_changes_nothing(self):
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Open"))
        self.script("issues.py")
        self.assertRegex(self.read(ISSUES + "README.md"), r"(?s)^# Issues\n\nBefore.*\n\nAfter\.\n$")
        before = self.files()
        self.script("issues.py")
        self.assertEqual(self.files(), before)

    def test_check_fails_on_an_outdated_board_and_changes_nothing(self):
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Open"))
        self.script("issues.py")
        self.script("issues.py", "--check")
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(20)))
        before = self.files()
        self.script("issues.py", "--check", fails=True)
        self.assertEqual(self.files(), before)

    def test_check_does_not_start_to_fail_because_a_week_has_passed(self):
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(6)))
        self.script("issues.py")
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(8)))
        self.script("issues.py", "--check")

    def test_an_issue_that_cannot_be_right_is_reported_and_nothing_changes(self):
        self.write(ISSUES + "APP-0001-a.md", issue(1, "Done", days_ago(9)))
        for name, content in {
            "APP-0002-typo.md": issue(2, "Finished"),
            "APP-0002-no-date.md": issue(2, "Done"),
            "APP-0002-bad-date.md": issue(2, "Done", "2026-13-01"),
            "APP-0002-other-number.md": issue(3, "Open"),
            "APP-0001-number-taken.md": issue(1, "Open"),
            "APP-2-bad-name.md": issue(2, "Open"),
        }.items():
            with self.subTest(name):
                self.write(ISSUES + name, content)
                before = self.files()
                self.assertIn(name, self.script("issues.py", fails=True))
                self.assertEqual(self.files(), before)
                self.assertIn(name, self.script("issues.py", "--check", fails=True))
                (self.main / ISSUES / name).unlink()


if __name__ == "__main__":
    unittest.main()
