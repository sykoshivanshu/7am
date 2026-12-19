from datetime import date
from pathlib import Path
import unittest

from scripts.trending_digest import parse_trending_page, render_digest


FIXTURE = Path(__file__).parent / "fixtures" / "trending.html"


class TrendingDigestTests(unittest.TestCase):
    def test_parses_repository_details_in_page_order(self) -> None:
        repositories = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

        self.assertEqual(
            [repo["url"] for repo in repositories],
            ["/octo/first-project", "/octo/second-project"],
        )
        self.assertEqual(repositories[0]["description"], "A useful & friendly project")
        self.assertEqual(repositories[0]["language"], "Python")
        self.assertEqual(repositories[0]["stars_today"], "1,234")
        self.assertEqual(repositories[1]["language"], "")

    def test_renders_dated_links_and_optional_metadata(self) -> None:
        repositories = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

        digest = render_digest(repositories, date(2026, 12, 18))

        self.assertIn("# GitHub Trending — 2026-12-18", digest)
        self.assertIn("[octo/first-project](https://github.com/octo/first-project)", digest)
        self.assertIn("A useful & friendly project", digest)
        self.assertIn("Language: Python · 1,234 stars today", digest)
        self.assertIn("Language: Not specified · 42 stars today", digest)
        self.assertIn("GitHub determines the selection and ranking.", digest)

    def test_empty_page_produces_an_explicit_empty_digest(self) -> None:
        digest = render_digest([], date(2026, 12, 18))

        self.assertIn("No repositories were listed", digest)


if __name__ == "__main__":
    unittest.main()
