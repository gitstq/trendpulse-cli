#!/usr/bin/env python3
"""
Product Hunt source fetcher.
Fetches trending products from Product Hunt.
"""

from typing import List, Optional
from datetime import datetime
import re

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class ProductHuntSource(BaseSource):
    """Fetch trending products from Product Hunt."""

    source_type = SourceType.PRODUCTHUNT
    name = "Product Hunt"
    description = "Trending products from Product Hunt"

    BASE_URL = "https://www.producthunt.com"

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch trending products from Product Hunt.

        Args:
            query: Optional search topic filter.
            **kwargs:
                category: Product category filter.
                time: 'today', 'past_week', 'past_month'.
        """
        html = self.client.get_html(
            f"{self.BASE_URL}/leaderboard/daily",
            timeout=self.config.timeout,
            use_cache=True,
        )
        if not html:
            return []

        return self._parse_leaderboard(html)

    def _parse_leaderboard(self, html: str) -> List[TrendItem]:
        """Parse Product Hunt leaderboard page."""
        items = []

        # Product Hunt uses client-side rendering, so we try to extract
        # from any embedded JSON data
        json_match = re.search(
            r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',
            html, re.DOTALL,
        )

        if json_match:
            try:
                import json
                data = json.loads(json_match.group(1))
                posts = self._extract_from_next_data(data)
                items.extend(posts)
            except (json.JSONDecodeError, KeyError):
                pass

        # Fallback: try meta tags and structured data
        if not items:
            items = self._parse_fallback(html)

        return items[:self.config.max_items]

    def _extract_from_next_data(self, data: dict) -> List[TrendItem]:
        """Extract products from Next.js data."""
        items = []
        try:
            # Navigate the Next.js data structure
            props = data.get("props", {})
            page_props = props.get("pageProps", {})

            # Try to find posts in various possible locations
            posts = []
            for key in ["posts", "leaderboardPosts", "products"]:
                if key in page_props:
                    posts = page_props[key]
                    break

            if isinstance(posts, list):
                for post in posts:
                    item = self._parse_ph_post(post)
                    if item:
                        items.append(item)
        except (KeyError, TypeError):
            pass

        return items

    def _parse_ph_post(self, post: dict) -> Optional[TrendItem]:
        """Parse a Product Hunt post."""
        name = post.get("name", "") or post.get("title", "")
        slug = post.get("slug", "")
        tagline = post.get("tagline", "") or post.get("description", "")

        if not name:
            return None

        url = f"{self.BASE_URL}/posts/{slug}" if slug else ""

        topics = post.get("topics", [])
        tags = []
        if isinstance(topics, list):
            tags = [t.get("name", "") for t in topics if isinstance(t, dict)]

        return self._make_item(
            title=name,
            url=url,
            content_type=ContentType.PRODUCT,
            description=tagline,
            score=post.get("votesCount", 0),
            comment_count=post.get("commentsCount", 0),
            tags=tags,
            extra={
                "tagline": tagline,
                "website": post.get("website", ""),
                "thumbnail": post.get("thumbnailUrl", ""),
            },
        )

    def _parse_fallback(self, html: str) -> List[TrendItem]:
        """Fallback parser using basic HTML patterns."""
        items = []
        # Try to find product links
        pattern = re.compile(
            r'href="/posts/([^"]+)"[^>]*>([^<]+)<',
        )
        seen = set()
        for match in pattern.finditer(html):
            slug, name = match.group(1), match.group(2).strip()
            if slug not in seen and name:
                seen.add(slug)
                items.append(self._make_item(
                    title=name,
                    url=f"{self.BASE_URL}/posts/{slug}",
                    content_type=ContentType.PRODUCT,
                ))
        return items
