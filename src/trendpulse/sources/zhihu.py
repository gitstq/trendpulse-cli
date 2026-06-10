#!/usr/bin/env python3
"""
Zhihu (知乎) source fetcher.
Fetches trending topics from Zhihu Hot List.
"""

from typing import List, Optional
import re

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class ZhihuSource(BaseSource):
    """Fetch trending topics from Zhihu (知乎)."""

    source_type = SourceType.ZHIHU
    name = "知乎热榜"
    description = "Trending topics from Zhihu Hot List"

    API_URL = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total"
    WEB_URL = "https://www.zhihu.com/hot"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch trending topics from Zhihu.

        Args:
            query: Optional keyword filter.
            **kwargs:
                category: Zhihu category ID.
                limit: Max items to fetch.
        """
        limit = kwargs.get("limit", self.config.max_items)

        # Try API first
        data = self.client.get(
            self.API_URL,
            params={"limit": limit},
            headers={
                "Accept": "application/json",
                "Referer": "https://www.zhihu.com/",
            },
            use_cache=True,
        )

        if data and "data" in data:
            return self._parse_api(data["data"], query)

        # Fallback to web scraping
        html = self.client.get_html(
            self.WEB_URL,
            timeout=self.config.timeout,
            use_cache=True,
        )
        if html:
            return self._parse_web(html, query)

        return []

    def _parse_api(self, items: list, query: Optional[str]) -> List[TrendItem]:
        """Parse Zhihu API response."""
        results = []
        for item in items:
            target = item.get("target", {})
            title = target.get("title", "")
            if not title:
                continue

            if query and query.lower() not in title.lower():
                continue

            excerpt = target.get("excerpt", "") or ""
            question_id = target.get("id", "")
            url = f"https://www.zhihu.com/question/{question_id}"

            # Extract metrics from detail_text
            detail = target.get("detail_text", "") or ""
            heat_match = re.search(r"(\d+)\s*(万)?热度", detail)
            heat = 0
            if heat_match:
                heat = int(heat_match.group(1))
                if heat_match.group(2) == "万":
                    heat *= 10000

            results.append(self._make_item(
                title=title,
                url=url,
                content_type=ContentType.DISCUSSION,
                description=excerpt[:200],
                score=heat,
                tags=["知乎", "热榜"],
                extra={"question_id": question_id, "heat": heat},
            ))

        return results[:self.config.max_items]

    def _parse_web(self, html: str, query: Optional[str]) -> List[TrendItem]:
        """Parse Zhihu web page as fallback."""
        results = []

        # Try to find hot list items
        pattern = re.compile(
            r'<div[^>]*class="HotItem[^"]*"[^>]*>.*?'
            r'href="(/question/\d+)"[^>]*>(.*?)</a>.*?'
            r'(?:HotItem-meta|class="[^"]*meta[^"]*")[^>]*>(.*?)</',
            re.DOTALL,
        )

        for match in pattern.finditer(html):
            url_path = match.group(1)
            title = re.sub(r"<[^>]+>", "", match.group(2)).strip()
            meta = re.sub(r"<[^>]+>", "", match.group(3)).strip()

            if not title:
                continue
            if query and query.lower() not in title.lower():
                continue

            results.append(self._make_item(
                title=title,
                url=f"https://www.zhihu.com{url_path}",
                content_type=ContentType.DISCUSSION,
                description=meta,
                tags=["知乎", "热榜"],
            ))

        return results[:self.config.max_items]
