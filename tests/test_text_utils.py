import unittest

from research_assistant.text_utils import compact_sources, detect_sections, normalize_whitespace


class TextUtilsTest(unittest.TestCase):
    def test_normalize_whitespace_compacts_text(self):
        self.assertEqual(normalize_whitespace("hello\n\n   world\t!"), "hello world !")

    def test_detect_sections_extracts_common_paper_sections(self):
        text = """
Abstract
This paper studies retrieval augmented generation.
Introduction
Research papers are hard to read.
Methods
We combine retrieval with language models.
Limitations
Evaluation is limited to a small corpus.
"""
        sections = detect_sections(text)

        self.assertIn("retrieval augmented generation", sections["abstract"])
        self.assertIn("hard to read", sections["introduction"])
        self.assertIn("language models", sections["methods"])
        self.assertIn("small corpus", sections["limitations"])

    def test_compact_sources_deduplicates_title_and_page(self):
        sources = compact_sources(
            [
                {"title": "Paper A", "page": 1},
                {"title": "Paper A", "page": 1},
                {"title": "Paper B", "page": 2},
            ]
        )

        self.assertEqual(sources, [{"title": "Paper A", "page": 1}, {"title": "Paper B", "page": 2}])


if __name__ == "__main__":
    unittest.main()
