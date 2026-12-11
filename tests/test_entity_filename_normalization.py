import unittest
from pathlib import Path
from unittest.mock import patch

from tools.heal import sanitize_filename
from tools.lint import find_missing_entities


class EntityFilenameNormalizationTests(unittest.TestCase):
    def test_sanitize_filename_preserves_single_spaces(self):
        self.assertEqual(sanitize_filename("Andrej Karpathy"), "Andrej Karpathy")

    def test_sanitize_filename_collapses_whitespace(self):
        self.assertEqual(sanitize_filename("Andrej\t  Karpathy"), "Andrej Karpathy")

    def test_sanitize_filename_still_removes_path_traversal(self):
        self.assertEqual(sanitize_filename("../../Outside Wiki"), "Outside Wiki")

    def test_multiword_entity_page_resolves_wikilinks(self):
        pages = [
            Path("wiki/sources/first.md"),
            Path("wiki/sources/second.md"),
            Path("wiki/sources/third.md"),
            Path("wiki/entities") / f"{sanitize_filename('Andrej Karpathy')}.md",
        ]
        contents = {
            pages[0]: "[[Andrej Karpathy]]",
            pages[1]: "[[Andrej Karpathy]]",
            pages[2]: "[[Andrej Karpathy]]",
            pages[3]: "Entity page",
        }

        with patch("tools.lint.read_file", side_effect=contents.__getitem__):
            missing = find_missing_entities(pages)

        self.assertNotIn("Andrej Karpathy", missing)


if __name__ == "__main__":
    unittest.main()
