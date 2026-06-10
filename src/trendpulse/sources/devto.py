#!/usr/bin/env python3
"""
DEV.to source fetcher.
Fetches trending articles from DEV.to.
"""

from typing import List, Optional
import re
from datetime import datetime

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class DevToSource(BaseSource):
    """Fetch trending articles from DEV.to."""

    source_type = SourceType.DEVTO
    name = "DEV.to"
    description = "Trending articles from DEV.to community"

    API_URL = "https://dev.to/api/articles"
    WEB_URL = "https://dev.to/trending"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch articles from DEV.to.

        Args:
            query: Optional search query or tag.
            **kwargs:
                tag: Filter by tag.
                top: Period filter (1=week, 2=month, 3=year, 4=alltime, 5=latest).
                limit: Max items to fetch.
        """
        limit = kwargs.get("limit", self.config.max_items)
        tag = kwargs.get("tag", "") or (query if query else "")

        params = {"per_page": limit, "top": 7}  # 7 = this week
        if tag:
            params["tag"] = tag

        data = self.client.get(
            self.API_URL,
            params=params,
            headers={"Accept": "application/json"},
            use_cache=True,
        )

        if data and isinstance(data, list):
            return self._parse_api(data, query)

        return []

    def _parse_api(self, articles: list, query: Optional[str]) -> List[TrendItem]:
        """Parse DEV.to API response."""
        results = []
        for article in articles:
            title = article.get("title", "")
            if not title:
                continue

            if query and query.lower() not in title.lower():
                continue

            # Parse date
            published = None
            if article.get("published_at"):
                try:
                    published = datetime.fromisoformat(
                        article["published_at"].replace("Z", "+00:00")
                    )
                except ValueError:
                    pass

            # Extract tags
            tag_list = article.get("tag_list", [])
            if isinstance(tag_list, str):
                tag_list = [tag_list]

            results.append(self._make_item(
                title=title,
                url=article.get("url", "") or article.get("canonical_url", ""),
                content_type=ContentType.ARTICLE,
                description=article.get("description", "")[:200],
                score=article.get("positive_reactions_count", 0),
                comment_count=article.get("comments_count", 0),
                author=article.get("user", {}).get("name", ""),
                tags=tag_list,
                published_at=published,
                extra={
                    "article_id": article.get("id"),
                    "reading_time": article.get("reading_time_minutes", 0),
                    "cover_image": article.get("cover_image", ""),
                },
            ))

        return results[:self.config.max_items]
