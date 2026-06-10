#!/usr/bin/env python3
"""
TechCrunch source fetcher.
Fetches latest tech news from TechCrunch.
"""

from typing import List, Optional
import re
from datetime import datetime

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class TechCrunchSource(BaseSource):
    """Fetch latest articles from TechCrunch."""

    source_type = SourceType.TECHCRUNCH
    name = "TechCrunch"
    description = "Latest tech news from TechCrunch"

    API_URL = "https://techcrunch.com/wp-json/wp/v2/posts"
    WEB_URL = "https://techcrunch.com"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch articles from TechCrunch.

        Args:
            query: Optional search keyword.
            **kwargs:
                category: Article category slug.
                limit: Max items to fetch.
        """
        limit = kwargs.get("limit", self.config.max_items)
        category = kwargs.get("category", "")

        # Try REST API
        params = {"per_page": limit, "orderby": "date"}
        if category:
            params["categories"] = category

        data = self.client.get(
            self.API_URL,
            params=params,
            headers={"Accept": "application/json"},
            use_cache=True,
        )

        if data and isinstance(data, list):
            return self._parse_api(data, query)

        # Fallback to web scraping
        html = self.client.get_html(
            self.WEB_URL,
            timeout=self.config.timeout,
            use_cache=True,
        )
        if html:
            return self._parse_web(html, query)

        return []

    def _parse_api(self, posts: list, query: Optional[str]) -> List[TrendItem]:
        """Parse TechCrunch REST API response."""
        results = []
        for post in posts:
            title = post.get("title", {}).get("rendered", "")
            if not title:
                continue

            # Clean HTML from title
            title = re.sub(r"<[^>]+>", "", title)

            if query and query.lower() not in title.lower():
                continue

            # Extract author
            author = ""
            if post.get("author") and isinstance(post.get("author"), int):
                author = f"Author #{post['author']}"

            # Extract categories
            category_ids = post.get("categories", [])

            # Parse date
            published = None
            if post.get("date"):
                try:
                    published = datetime.fromisoformat(
                        post["date"].replace("Z", "+00:00")
                    )
                except ValueError:
                    pass

            results.append(self._make_item(
                title=title,
                url=post.get("link", ""),
                content_type=ContentType.NEWS,
                description=re.sub(
                    r"<[^>]+>", "",
                    post.get("excerpt", {}).get("rendered", ""),
                ).strip()[:200],
                tags=["TechCrunch"] + [str(c) for c in category_ids],
                published_at=published,
                extra={
                    "post_id": post.get("id"),
                    "featured_media": post.get("featured_media"),
                },
            ))

        return results[:self.config.max_items]

    def _parse_web(self, html: str, query: Optional[str]) -> List[TrendItem]:
        """Parse TechCrunch web page as fallback."""
        results = []

        pattern = re.compile(
            r'<h2[^>]*class="[^"]*post-block__title[^"]*"[^>]*>.*?'
            r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
            re.DOTALL,
        )

        for match in pattern.finditer(html):
            url = match.group(1)
            title = re.sub(r"<[^>]+>", "", match.group(2)).strip()

            if not title:
                continue
            if query and query.lower() not in title.lower():
                continue

            results.append(self._make_item(
                title=title,
                url=url,
                content_type=ContentType.NEWS,
                tags=["TechCrunch"],
            ))

        return results[:self.config.max_items]
