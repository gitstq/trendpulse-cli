#!/usr/bin/env python3
"""
Rich terminal formatter for TrendPulse output.
"""

from typing import Optional

from ..core.models import TrendItem, ResearchReport


class RichFormatter:
    """Format output using Rich library for beautiful terminal display."""

    def __init__(self, compact: bool = False):
        self.compact = compact

    def format_report(self, report: ResearchReport) -> str:
        """Format a full research report for terminal display."""
        lines = []
        lines.append(self._header(report))
        lines.append("")

        if report.summary:
            lines.append(self._summary(report.summary))
            lines.append("")

        lines.append(self._items_table(report.items))
        lines.append("")

        if report.key_patterns:
            lines.append(self._key_patterns(report.key_patterns))
            lines.append("")

        lines.append(self._footer(report))
        return "\n".join(lines)

    def format_items(self, items: list) -> str:
        """Format a list of trend items."""
        return self._items_table(items)

    def _header(self, report: ResearchReport) -> str:
        """Format report header."""
        lines = [
            "=" * 60,
            f"  TrendPulse Research Report",
            f"  Query: {report.query}",
            f"  Items: {report.total_items} | Sources: {', '.join(report.sources_used)}",
            f"  Generated: {report.created_at.strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
        ]
        return "\n".join(lines)

    def _summary(self, summary: str) -> str:
        """Format AI summary section."""
        lines = [
            "-" * 40,
            "  AI Summary",
            "-" * 40,
            summary,
        ]
        return "\n".join(lines)

    def _items_table(self, items: list) -> str:
        """Format items as a text table."""
        if not items:
            return "  No items found."

        lines = [
            f"  {'#':>3}  {'Score':>8}  {'Source':<14}  {'Title'}",
            f"  {'---':>3}  {'--------':>8}  {'--------------':<14}  {'-----'}",
        ]

        for i, item in enumerate(items, 1):
            title = item.title[:60] + "..." if len(item.title) > 60 else item.title
            lines.append(
                f"  {i:>3}  {item.display_score:>8}  {item.source.value:<14}  {title}"
            )

        return "\n".join(lines)

    def _key_patterns(self, patterns: list) -> str:
        """Format key patterns section."""
        lines = ["  Key Patterns:"]
        for i, pattern in enumerate(patterns, 1):
            lines.append(f"    {i}. {pattern}")
        return "\n".join(lines)

    def _footer(self, report: ResearchReport) -> str:
        """Format report footer."""
        breakdown = report.source_breakdown
        parts = [f"{k}: {v}" for k, v in sorted(breakdown.items())]
        lines = [
            "-" * 40,
            f"  Source Breakdown: {', '.join(parts)}",
            f"  Powered by TrendPulse-CLI v1.0.0",
            "=" * 60,
        ]
        return "\n".join(lines)
