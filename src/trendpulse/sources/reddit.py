#!/usr/bin/env python3
"""
Reddit source fetcher.
Fetches trending posts from Reddit using public JSON API.
"""

from typing import List, Optional
from datetime import datetime

from .base import BaseSource
from ..core.models import TrendItem, SourceType, ContentType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class RedditSource(BaseSource):
    """Fetch trending posts from Reddit."""

    source_type = SourceType.REDDIT
    name = "Reddit"
    description = "Trending posts from Reddit"

    BASE_URL = "https://www.reddit.com"

    # Popular tech subreddits
    DEFAULT_SUBREDDITS = [
        "programming", "technology", "machinelearning",
        "python", "javascript", "webdev", "datascience",
        "artificial", "LocalLLaMA", "ChatGPT", "opensource",
    ]

    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch posts from Reddit.

        Args:
            query: Subreddit name(s), comma-separated. Default: popular tech subreddits.
            **kwargs:
                sort: 'hot', 'new', 'top', 'rising'.
                time: 'hour', 'day', 'week', 'month', 'year', 'all'.
                limit: Max items per subreddit.
        """
        sort = kwargs.get("sort", "hot")
        time_filter = kwargs.get("time", "day")
        limit = kwargs.get("limit", 10)

        if query:
            subreddits = [s.strip() for s in query.split(",")]
        else:
            subreddits = self.DEFAULT_SUBREDDITS

        items = []
        for sub in subreddits:
            sub_items = self._fetch_subreddit(sub, sort, time_filter, limit)
            items.extend(sub_items)

        # Sort by score descending
        items.sort(key=lambda x: x.score, reverse=True)
        return items[:self.config.max_items]

    def _fetch_subreddit(
        self, subreddit: str, sort: str, time_filter: str, limit: int
    ) -> List[TrendItem]:
        """Fetch posts from a single subreddit."""
        url = f"{self.BASE_URL}/r/{subreddit}/{sort}.json"
        data = self.client.get(
            url,
            params={"t": time_filter, "limit": limit},
            headers={"Accept": "application/json"},
            use_cache=True,
        )
        if not data or "data" not in data or "children" not in data["data"]:
            return []

        items = []
        for child in data["data"]["children"]:
            post = child.get("data", {})
            if post.get("stickied") or post.get("is_self") and not post.get("selftext"):
                continue

            item = self._parse_post(post, subreddit)
            if item:
                items.append(item)

        return items

    def _parse_post(self, post: dict, subreddit: str) -> Optional[TrendItem]:
        """Parse a Reddit post into TrendItem."""
        title = post.get("title", "")
        if not title:
            return None

        url = post.get("url", "")
        if url.startswith("/r/"):
            url = f"{self.BASE_URL}{url}"

        # Determine content type
        if post.get("is_self"):
            content_type = ContentType.DISCUSSION
        elif any(ext in url.lower() for ext in [".mp4", ".gif", "youtu", "vimeo"]):
            content_type = ContentType.VIDEO
        else:
            content_type = ContentType.ARTICLE

        # Parse creation time
        created = None
        if post.get("created_utc"):
            try:
                created = datetime.fromtimestamp(post["created_utc"])
            except (ValueError, OSError):
                pass

        return self._make_item(
            title=title,
            url=url,
            content_type=content_type,
            description=post.get("selftext", "")[:200],
            score=post.get("score", 0),
            comment_count=post.get("num_comments", 0),
            author=post.get("author", ""),
            tags=[subreddit],
            published_at=created,
            extra={
                "subreddit": subreddit,
                "upvote_ratio": post.get("upvote_ratio", 0),
                "awards": post.get("total_awards_received", 0),
            },
        )
