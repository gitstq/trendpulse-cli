#!/usr/bin/env python3
"""
GitHub Trending source fetcher.
Fetches trending repositories from GitHub.
"""

from typing import List, Optional
from datetime import datetime
import re

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class GitHubSource(BaseSource):
    """Fetch trending repositories from GitHub."""

    source_type = SourceType.GITHUB
    name = "GitHub Trending"
    description = "Trending repositories on GitHub"

    BASE_URL = "https://github.com/trending"

    # Language filter options
    LANGUAGES = [
        "python", "javascript", "typescript", "rust", "go", "java",
        "c++", "c", "c#", "ruby", "php", "swift", "kotlin", "dart",
        "",  # All languages
    ]

    # Time range options
    RANGES = {
        "daily": "",
        "weekly": "?since=weekly",
        "monthly": "?since=monthly",
    }

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch trending repos from GitHub.

        Args:
            query: Optional language filter (e.g., 'python').
            **kwargs:
                range: Time range ('daily', 'weekly', 'monthly').
                since: Alias for range.
        """
        time_range = kwargs.get("range") or kwargs.get("since", "daily")
        language = query or kwargs.get("language", "")

        url = self.BASE_URL
        if language:
            url += f"/{language}"
        url += self.RANGES.get(time_range, "")

        html = self.client.get_html(url, timeout=self.config.timeout)
        if not html:
            return []

        return self._parse_trending(html)

    def _parse_trending(self, html: str) -> List[TrendItem]:
        """Parse GitHub trending page HTML."""
        items = []

        # Pattern for repo articles
        article_pattern = re.compile(
            r'<article class="Box-row">(.*?)</article>',
            re.DOTALL,
        )

        for match in article_pattern.finditer(html):
            block = match.group(1)

            # Extract repo name (org/repo)
            repo_match = re.search(r'href="/([^"]+)"', block)
            if not repo_match:
                continue
            full_name = repo_match.group(1)

            # Extract description
            desc_match = re.search(
                r'<p class="col-9[^"]*">\s*(.*?)\s*</p>',
                block, re.DOTALL,
            )
            description = ""
            if desc_match:
                description = re.sub(r"<[^>]+>", "", desc_match.group(1)).strip()

            # Extract language
            lang_match = re.search(
                r'itemprop="programmingLanguage">\s*(\w+)\s*<',
                block,
            )
            language = lang_match.group(1) if lang_match else ""

            # Extract total stars
            stars_match = re.search(
                r'href="/[^"]+/stargazers"\s*>\s*[\s\S]*?(\d[\d,]*)\s*',
                block,
            )
            total_stars = 0
            if stars_match:
                total_stars = int(stars_match.group(1).replace(",", ""))

            # Extract today's stars
            today_match = re.search(
                r'(\d[\d,]*)\s*stars today',
                block,
            )
            today_stars = 0
            if today_match:
                today_stars = int(today_match.group(1).replace(",", ""))

            # Extract forks
            forks_match = re.search(
                r'href="/[^"]+/forks"\s*>\s*[\s\S]*?(\d[\d,]*)\s*',
                block,
            )
            forks = 0
            if forks_match:
                forks = int(forks_match.group(1).replace(",", ""))

            items.append(self._make_item(
                title=full_name,
                url=f"https://github.com/{full_name}",
                content_type=ContentType.REPOSITORY,
                description=description,
                score=today_stars,
                language=language,
                tags=[language] if language else [],
                extra={
                    "total_stars": total_stars,
                    "forks": forks,
                    "today_stars": today_stars,
                },
            ))

        return items[:self.config.max_items]
