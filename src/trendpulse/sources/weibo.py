#!/usr/bin/env python3
"""
Weibo (微博) source fetcher.
Fetches trending topics from Weibo Hot Search.
"""

from typing import List, Optional
import re

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class WeiboSource(BaseSource):
    """Fetch trending topics from Weibo (微博)."""

    source_type = SourceType.WEIBO
    name = "微博热搜"
    description = "Trending topics from Weibo Hot Search"

    API_URL = "https://weibo.com/ajax/side/hotSearch"
    WEB_URL = "https://s.weibo.com/top/summary"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch trending topics from Weibo.

        Args:
            query: Optional keyword filter.
            **kwargs:
                category: 'all', 'realtime', 'movie', 'tv', etc.
                limit: Max items to fetch.
        """
        limit = kwargs.get("limit", self.config.max_items)
        category = kwargs.get("category", "all")

        # Try API first
        data = self.client.get(
            self.API_URL,
            headers={
                "Accept": "application/json",
                "Referer": "https://weibo.com/",
            },
            use_cache=True,
        )

        if data and "data" in data and "realtime" in data["data"]:
            return self._parse_api(data["data"]["realtime"], query, limit)

        # Fallback to web scraping
        html = self.client.get_html(
            self.WEB_URL,
            timeout=self.config.timeout,
            use_cache=True,
        )
        if html:
            return self._parse_web(html, query)

        return []

    def _parse_api(self, items: list, query: Optional[str], limit: int) -> List[TrendItem]:
        """Parse Weibo API response."""
        results = []
        for item in items:
            word = item.get("word", "")
            if not word:
                continue

            if query and query.lower() not in word.lower():
                continue

            note = item.get("note", "") or ""
            num = item.get("num", 0)
            label_name = item.get("label_name", "")

            # Build URL from word
            encoded_word = word.replace("#", "").replace("+", "%2B")
            url = f"https://s.weibo.com/weibo?q=%23{encoded_word}%23"

            tags = ["微博", "热搜"]
            if label_name:
                tags.append(label_name)

            results.append(self._make_item(
                title=word,
                url=url,
                content_type=ContentType.POST,
                description=note[:200],
                score=num,
                tags=tags,
                extra={
                    "hot_level": label_name,
                    "raw_num": num,
                },
            ))

        return results[:limit]

    def _parse_web(self, html: str, query: Optional[str]) -> List[TrendItem]:
        """Parse Weibo web page as fallback."""
        results = []

        pattern = re.compile(
            r'<td[^>]*class="td-02"[^>]*>.*?'
            r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?'
            r'<span>(\d+)</span>',
            re.DOTALL,
        )

        for match in pattern.finditer(html):
            url = match.group(1)
            title = re.sub(r"<[^>]+>", "", match.group(2)).strip()
            heat = int(match.group(3)) if match.group(3) else 0

            if not title:
                continue
            if query and query.lower() not in title.lower():
                continue

            if not url.startswith("http"):
                url = f"https://s.weibo.com{url}"

            results.append(self._make_item(
                title=title,
                url=url,
                content_type=ContentType.POST,
                score=heat,
                tags=["微博", "热搜"],
            ))

        return results[:self.config.max_items]
