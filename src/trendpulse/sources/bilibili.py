#!/usr/bin/env python3
"""
Bilibili source fetcher.
Fetches trending videos from Bilibili.
"""

from typing import List, Optional
import re

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class BilibiliSource(BaseSource):
    """Fetch trending videos from Bilibili (B站)."""

    source_type = SourceType.BILIBILI
    name = "B站热门"
    description = "Trending videos from Bilibili"

    API_URL = "https://api.bilibili.com/x/web-interface/ranking/v2"
    POPULAR_URL = "https://api.bilibili.com/x/web-interface/popular"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch trending videos from Bilibili.

        Args:
            query: Optional search query.
            **kwargs:
                ranking_type: 'all', 'origin', 'weekly', 'monthly'.
                page: Page number for popular videos.
                limit: Max items to fetch.
        """
        limit = kwargs.get("limit", self.config.max_items)
        ranking_type = kwargs.get("ranking_type", "all")

        # Try ranking API first
        data = self.client.get(
            self.API_URL,
            params={"rid": 0, "type": "all"},
            headers={
                "Accept": "application/json",
                "Referer": "https://www.bilibili.com/v/popular/rank/all",
            },
            use_cache=True,
        )

        if data and "data" in data and "list" in data["data"]:
            return self._parse_ranking(data["data"]["list"], query, limit)

        # Fallback to popular API
        data = self.client.get(
            self.POPULAR_URL,
            params={"ps": limit, "pn": 1},
            headers={
                "Accept": "application/json",
                "Referer": "https://www.bilibili.com/v/popular/all",
            },
            use_cache=True,
        )

        if data and "data" in data and "list" in data["data"]:
            return self._parse_popular(data["data"]["list"], query, limit)

        return []

    def _parse_ranking(self, items: list, query: Optional[str], limit: int) -> List[TrendItem]:
        """Parse Bilibili ranking API response."""
        results = []
        for item in items:
            title = item.get("title", "")
            if not title:
                continue

            if query and query.lower() not in title.lower():
                continue

            # Clean HTML tags from title
            title = re.sub(r"<[^>]+>", "", title)

            owner = item.get("owner", {})
            stat = item.get("stat", {})

            results.append(self._make_item(
                title=title,
                url=f"https://www.bilibili.com/video/{item.get('bvid', '')}",
                content_type=ContentType.VIDEO,
                description=item.get("desc", "") or item.get("title", ""),
                score=stat.get("view", 0),
                comment_count=stat.get("reply", 0),
                author=owner.get("name", ""),
                tags=item.get("tag", "").split(",") if item.get("tag") else [],
                thumbnail_url=item.get("pic", ""),
                extra={
                    "bvid": item.get("bvid", ""),
                    "aid": item.get("aid", 0),
                    "views": stat.get("view", 0),
                    "danmaku": stat.get("danmaku", 0),
                    "likes": stat.get("like", 0),
                    "coins": stat.get("coin", 0),
                    "favorites": stat.get("favorite", 0),
                    "share": stat.get("share", 0),
                    "duration": item.get("duration", ""),
                    "pubdate": item.get("pubdate", 0),
                },
            ))

        return results[:limit]

    def _parse_popular(self, items: list, query: Optional[str], limit: int) -> List[TrendItem]:
        """Parse Bilibili popular API response."""
        results = []
        for item in items:
            title = item.get("title", "")
            if not title:
                continue

            if query and query.lower() not in title.lower():
                continue

            title = re.sub(r"<[^>]+>", "", title)
            owner = item.get("owner", {})
            stat = item.get("stat", {})

            results.append(self._make_item(
                title=title,
                url=f"https://www.bilibili.com/video/{item.get('bvid', '')}",
                content_type=ContentType.VIDEO,
                description=item.get("desc", "") or title,
                score=stat.get("view", 0),
                comment_count=stat.get("reply", 0),
                author=owner.get("name", ""),
                tags=item.get("tag", "").split(",") if item.get("tag") else [],
                extra={
                    "bvid": item.get("bvid", ""),
                    "views": stat.get("view", 0),
                    "likes": stat.get("like", 0),
                },
            ))

        return results[:limit]
