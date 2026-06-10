#!/usr/bin/env python3
"""
JSON formatter for TrendPulse output.
"""

import json
from datetime import datetime
from typing import Optional

from ..core.models import TrendItem, ResearchReport


class JSONFormatter:
    """Format output as JSON."""

    def __init__(self, compact: bool = False):
        self.compact = compact

    def format_report(self, report: ResearchReport) -> str:
        """Format a full research report as JSON."""
        data = {
            "query": report.query,
            "total_items": report.total_items,
            "sources_used": report.sources_used,
            "created_at": report.created_at.isoformat(),
            "summary": report.summary,
            "key_patterns": report.key_patterns,
            "source_breakdown": report.source_breakdown,
            "items": [self._serialize_item(item) for item in report.items],
        }
        indent = None if self.compact else 2
        return json.dumps(data, indent=indent, ensure_ascii=False, default=str)

    def format_items(self, items: list) -> str:
        """Format a list of trend items as JSON."""
        data = [self._serialize_item(item) for item in items]
        indent = None if self.compact else 2
        return json.dumps(data, indent=indent, ensure_ascii=False, default=str)

    def _serialize_item(self, item: TrendItem) -> dict:
        """Serialize a TrendItem to dict."""
        return {
            "title": item.title,
            "url": item.url,
            "source": item.source.value,
            "content_type": item.content_type.value,
            "description": item.description,
            "score": item.score,
            "display_score": item.display_score,
            "comment_count": item.comment_count,
            "author": item.author,
            "language": item.language,
            "tags": item.tags,
            "published_at": item.published_at.isoformat() if item.published_at else None,
            "extra": item.extra,
        }
