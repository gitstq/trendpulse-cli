#!/usr/bin/env python3
"""
Core data models for TrendPulse-CLI.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from enum import Enum


class SourceType(Enum):
    """Supported data source types."""
    GITHUB = "github"
    HACKERNEWS = "hackernews"
    PRODUCTHUNT = "producthunt"
    REDDIT = "reddit"
    ZHIHU = "zhihu"
    WEIBO = "weibo"
    BILIBILI = "bilibili"
    TECHCRUNCH = "techcrunch"
    DEVTO = "devto"


class ContentType(Enum):
    """Types of aggregated content."""
    REPOSITORY = "repository"
    ARTICLE = "article"
    POST = "post"
    VIDEO = "video"
    PRODUCT = "product"
    DISCUSSION = "discussion"
    NEWS = "news"


@dataclass
class TrendItem:
    """A single trend item from any source."""
    title: str
    url: str
    source: SourceType
    content_type: ContentType
    description: str = ""
    score: int = 0
    comment_count: int = 0
    author: str = ""
    language: str = ""
    tags: List[str] = field(default_factory=list)
    published_at: Optional[datetime] = None
    thumbnail_url: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def display_score(self) -> str:
        """Format score for display."""
        if self.score >= 10000:
            return f"{self.score / 10000:.1f}w"
        elif self.score >= 1000:
            return f"{self.score / 1000:.1f}k"
        return str(self.score)


@dataclass
class ResearchReport:
    """A compiled research report."""
    query: str
    items: List[TrendItem] = field(default_factory=list)
    summary: str = ""
    key_patterns: List[str] = field(default_factory=list)
    sources_used: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    meta: dict = field(default_factory=dict)

    @property
    def total_items(self) -> int:
        return len(self.items)

    @property
    def source_breakdown(self) -> dict:
        breakdown = {}
        for item in self.items:
            src = item.source.value
            breakdown[src] = breakdown.get(src, 0) + 1
        return breakdown
