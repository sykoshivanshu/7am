#!/usr/bin/env python3
"""Create a dated Markdown digest from GitHub's daily trending page."""

from __future__ import annotations

import argparse
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


TRENDING_URL = "https://github.com/trending?since=daily"
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "daily"


class _TrendingParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.repositories: list[dict[str, str]] = []
        self._article: dict[str, str] | None = None
        self._article_text: list[str] = []
        self._in_heading = False
        self._in_description = False
        self._in_language = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "article" and self._article is None:
            self._article = {"url": "", "description": "", "language": ""}
            self._article_text = []
        elif self._article is not None:
            if tag == "h2":
                self._in_heading = True
            elif tag == "a" and self._in_heading:
                href = attributes.get("href", "")
                if re.fullmatch(r"/[^/\s]+/[^/\s]+", href):
                    self._article["url"] = href
            elif tag == "p" and not self._article["description"]:
                self._in_description = True
            elif tag == "span" and attributes.get("itemprop") == "programmingLanguage":
                self._in_language = True

    def handle_endtag(self, tag: str) -> None:
        if self._article is None:
            return
        if tag == "h2":
            self._in_heading = False
        elif tag == "p":
            self._in_description = False
        elif tag == "span" and self._in_language:
            self._in_language = False
        elif tag == "article":
            if self._article["url"]:
                article_text = " ".join(self._article_text)
                stars = re.search(r"([\d,]+)\s+stars?\s+today", article_text, re.IGNORECASE)
                self._article["stars_today"] = stars.group(1) if stars else ""
                self.repositories.append(self._article)
            self._article = None
            self._article_text = []
            self._in_heading = False
            self._in_description = False
            self._in_language = False

    def handle_data(self, data: str) -> None:
        if self._article is None:
            return
        text = " ".join(data.split())
        if not text:
            return
        self._article_text.append(text)
        if self._in_description:
            self._article["description"] += text
        if self._in_language:
            self._article["language"] += text


def parse_trending_page(html: str) -> list[dict[str, str]]:
    """Extract repositories in the order GitHub displays them."""
    parser = _TrendingParser()
    parser.feed(html)
    return parser.repositories


def _escape_cell(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def render_digest(repositories: list[dict[str, str]], digest_date: date) -> str:
    lines = [
        f"# GitHub Trending — {digest_date.isoformat()}",
        "",
        f"Daily trending repositories, collected from [GitHub Trending]({TRENDING_URL}).",
        "",
        "Repositories are listed in GitHub's displayed order; GitHub determines the selection and ranking.",
        "",
    ]
    if not repositories:
        lines.extend(["No repositories were listed on the trending page.", ""])
        return "\n".join(lines)

    for index, repository in enumerate(repositories, start=1):
        name = repository["url"].strip("/")
        description = _escape_cell(repository.get("description", "").strip())
        language = _escape_cell(repository.get("language", "").strip()) or "Not specified"
        stars_today = repository.get("stars_today", "").strip()
        stars = f" · {stars_today} stars today" if stars_today else ""
        lines.append(f"{index}. **[{name}](https://github.com/{name})** — {description}")
        lines.append(f"   - Language: {language}{stars}")
    lines.append("")
    return "\n".join(lines)


def fetch_trending_page() -> str:
    request = Request(
        TRENDING_URL,
        headers={"User-Agent": "7am-daily-github-trending-digest/1.0"},
    )
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        help="Digest date in YYYY-MM-DD format (defaults to today's date in Asia/Kolkata).",
    )
    args = parser.parse_args()
    digest_date = args.date or datetime.now(ZoneInfo("Asia/Kolkata")).date()

    repositories = parse_trending_page(fetch_trending_page())
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{digest_date.isoformat()}.md"
    output_path.write_text(render_digest(repositories, digest_date), encoding="utf-8")
    print(f"Wrote {len(repositories)} repositories to {output_path}")


if __name__ == "__main__":
    main()
