import json
import unittest

from support import ProjectTest


class LinksTest(ProjectTest):
    def setUp(self):
        super().setUp()
        self.write("docs/README.md", "# Docs\n\n- [Page](page.md)\n")
        self.write("docs/page.md", "# Page\n\n## Same name\n\n## Same name\n\n## A `tool` & more: yes!\n")

    def test_sound_links_are_not_reported(self):
        self.write("docs/with space.md", "# Space\n")
        self.write("docs/README.md", """# Docs
- [Page](page.md), [with space](with%20space.md), [also](<with space.md>)
- [first](page.md#same-name), [second](page.md#same-name-1), [special](page.md#a-tool--more-yes)
- [here](#docs), [folder](../docs/), [root](/docs/page.md "title"), [code](../src/a.py#L1)
- [web](https://example.com/nope.md), [mail](mailto:a@example.com), [reference][r], <a href="page.md">html</a>

[r]: page.md
""")
        self.write("src/a.py", "# docs/page.md, docs/page.md#same-name. https://example.com/docs/nope.md docs/<name>.md docs/*.md\n")
        self.script("links.py")

    def test_a_broken_link_is_reported_with_its_place_in_any_form(self):
        for link in (
            "[a](nope.md)", '[a](nope.md "title")', "[a](<nope.md>)", "![a](nope.png)", "[a][r]\n\n[r]: nope.md", '<a href="nope.md">a</a>',
            "[a](page.md) and [b](nope.md)", "[`a`](nope.md)", "[a](/docs/nope.md)", "[a](../../outside.md)", "    [a](nope.md)",
            "[a](#nope)", "[a](README.md#nope)", "```\n## Nope\n```\n[a](#nope)",
        ):
            with self.subTest(link):
                self.write("docs/page.md", f"# Page\n\n{link}\n")
                line = 2 + len(link.splitlines())
                self.assertIn(f"docs/page.md:{line}:", self.script("links.py", fails=True))

    def test_links_in_files_outside_docs_are_checked_too(self):
        for path in ("README.md", "AGENTS.md", ".claude/skills/x/SKILL.md", ".github/pull_request_template.md"):
            self.write(path, "[a](nope.md)\n")
        report = self.script("links.py", fails=True)
        for path in ("README.md", "AGENTS.md", ".claude/skills/x/SKILL.md", ".github/pull_request_template.md"):
            self.assertIn(f"{path}:1:", report)

    def test_examples_in_fenced_and_inline_code_are_not_links(self):
        self.write("docs/page.md", "# Page\n\n`[a](nope.md)`\n\n````\n```\n[a](nope.md)\n```\n[a](nope.md)\n````\n\n~~~\n[a](nope.md)\n~~~\n")
        self.script("links.py")

    def test_a_link_to_a_file_that_git_ignores_is_broken_for_everyone_else(self):
        self.write(".gitignore", "build/\n")
        self.write("build/out.txt", "x")
        self.write("docs/page.md", "[a](../build/out.txt)\n")
        self.assertIn("docs/page.md:1:", self.script("links.py", fails=True))

    def test_a_link_to_a_placeholder_of_the_sandbox_is_broken(self):
        # Claude Code's sandbox puts a device there. Only root can create one, so this is a link to one.
        (self.main / ".profile").symlink_to("/dev/null")
        self.write("docs/page.md", "[a](../.profile)\n")
        self.assertIn("docs/page.md:1:", self.script("links.py", fails=True))

    def test_a_missing_page_named_in_code_is_reported(self):
        for path in ("docs/nope.md", "docs/page.md#nope", ".claude/skills/nope/SKILL.md", "AGENTS.md"):
            with self.subTest(path):
                self.write("justfile", f"# The rules:\n# {path}\n")
                self.assertIn("justfile:2:", self.script("links.py", fails=True))

    def test_every_page_is_in_the_index_of_its_own_directory(self):
        self.write("docs/README.md", "# Docs\n\n- [Page](page.md)\n- [Deep](more/deep.md)\n")
        self.write("docs/more/README.md", "# More\n")
        self.write("docs/more/deep.md", "# Deep\n")
        report = self.script("links.py", fails=True)
        self.assertIn("docs/more/README.md", report)
        self.assertIn("docs/more/deep.md", report)
        self.write("docs/README.md", "# Docs\n\n- [Page](page.md)\n- [More](more/README.md)\n")
        self.write("docs/more/README.md", "# More\n\n- [Deep](deep.md)\n")
        self.script("links.py")

    def test_markdown_outside_docs_needs_an_exception(self):
        self.write("README.md", "# App\n")
        self.write("src/NOTES.md", "# Notes\n")
        self.assertIn("src/NOTES.md", self.script("links.py", fails=True))
        self.write("harness.json", json.dumps({"issuePrefix": "APP", "markdownOutsideDocs": ["src/NOTES.md"]}))
        self.script("links.py")

    def test_agents_md_has_at_most_200_lines(self):
        self.write("AGENTS.md", "x\n" * 200)
        self.script("links.py")
        self.write("AGENTS.md", "x\n" * 201)
        self.assertIn("AGENTS.md", self.script("links.py", fails=True))


if __name__ == "__main__":
    unittest.main()
