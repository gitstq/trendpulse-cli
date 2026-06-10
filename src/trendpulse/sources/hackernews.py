#!/usr/bin/env python3
"""
Hacker News source fetcher.
Fetches top stories and search results from HN API.
"""

from typing import List, Optional

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class HackerNewsSource(BaseSource):
    """Fetch trending stories from Hacker News."""

    source_type = SourceType.HACKERNEWS
    name = "Hacker News"
    description = "Top stories from Hacker News"

    API_BASE = "https://hacker-news.firebaseio.com/v0"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch stories from Hacker News.

        Args:
            query: Optional search query (uses Algolia HN Search API).
            **kwargs:
                story_type: 'top', 'new', 'best', 'show', 'ask', 'job'.
                limit: Max items to fetch.
        """
        story_type = kwargs.get("story_type", "top")
        limit = kwargs.get("limit", self.config.max_items)

        if query:
            return self._search(query, limit)

        return self._fetch_stories(story_type, limit)

    def _fetch_stories(self, story_type: str, limit: int) -> List[TrendItem]:
        """Fetch stories by type from HN API."""
        endpoint_map = {
            "top": "topstories",
            "new": "newstories",
            "best": "beststories",
            "show": "showstories",
            "ask": "askstories",
            "job": "jobstories",
        }
        endpoint = endpoint_map.get(story_type, "topstories")

        ids_data = self.client.get(
            f"{self.API_BASE}/{endpoint}.json",
            use_cache=True,
        )
        if not ids_data:
            return []

        ids = ids_data[:limit]
        items = []

        for item_id in ids:
            item_data = self.client.get(
                f"{self.API_BASE}/item/{item_id}.json",
                use_cache=True,
            )
            if item_data and not item_data.get("deleted"):
                item = self._parse_item(item_data)
                if item:
                    items.append(item)

        return items

    def _search(self, query: str, limit: int) -> List[TrendItem]:
        """Search HN via Algolia API."""
        data = self.client.get(
            "https://hn.algolia.com/api/v1/search",
            params={
                "query": query,
                "tags": "story",
                "hitsPerPage": limit,
            },
            use_cache=True,
        )
        if not data or "hits" not in data:
            return []

        items = []
        for hit in data["hits"]:
            item = self._parse_algolia_hit(hit)
            if item:
                items.append(item)
        return items

    def _parse_item(self, data: dict) -> Optional[TrendItem]:
        """Parse a HN API item into TrendItem."""
        title = data.get("title", "")
        url = data.get("url", "")
        if not url:
            url = f"https://news.ycombinator.com/item?id={data.get('id', '')}"

        return self._make_item(
            title=title,
            url=url,
            content_type=ContentType.ARTICLE,
            description=data.get("title", ""),
            score=data.get("score", 0),
            comment_count=data.get("descendants", 0),
            author=data.get("by", ""),
            extra={"hn_id": data.get("id")},
        )

    def _parse_algolia_hit(self, hit: dict) -> Optional[TrendItem]:
        """Parse an Algolia search hit into TrendItem."""
        title = hit.get("title", "")
        url = hit.get("url", "")
        if not url:
            url = f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"

        return self._make_item(
            title=title,
            url=url,
            content_type=ContentType.ARTICLE,
            description=title,
            score=hit.get("points", 0),
            comment_count=hit.get("num_comments", 0),
            author=hit.get("author", ""),
            tags=hit.get("_tags", []),
            extra={"hn_id": hit.get("objectID")},
        )
