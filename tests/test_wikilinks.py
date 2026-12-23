import unittest
from unittest.mock import patch

from tools import build_graph, lint
from tools._utils import WIKI_DIR, extract_wikilinks


class WikiLinkTests(unittest.TestCase):
    def test_targets_are_normalized_before_deduplication(self):
        text = "[[Ada|author]] [[Ada#Notes|notes]] [[Ada]] [[#Local]]"
        self.assertEqual(extract_wikilinks(text), ["Ada", "Ada", "Ada"])
        self.assertEqual(extract_wikilinks(text, unique=True), ["Ada"])

    def test_lint_and_graph_resolve_the_same_target(self):
        source, target = WIKI_DIR / "IndexPage.md", WIKI_DIR / "Ada.md"
        pages = [source, target]
        contents = {source: "[[Ada#Notes|author]]", target: ""}
        with patch.object(lint, "all_wiki_pages", return_value=pages), patch.object(
            lint, "read_file", side_effect=contents.get
        ):
            self.assertEqual(lint.find_broken_links(pages), [])
            self.assertEqual(lint.find_orphans(pages), [source])

        with patch.object(build_graph, "read_file", side_effect=contents.get):
            edges = build_graph.build_extracted_edges(pages)
        self.assertEqual([(e["from"], e["to"]) for e in edges], [("IndexPage", "Ada")])
