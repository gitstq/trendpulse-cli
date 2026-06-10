#!/usr/bin/env python3
"""
Markdown formatter for TrendPulse output.
"""

from typing import Optional

from ..core.models import TrendItem, ResearchReport


class MarkdownFormatter:
    """Format output as Markdown."""

    def __init__(self, compact: bool = False):
        self.compact = compact

    def format_report(self, report: ResearchReport) -> str:
        """Format a full research report as Markdown."""
        lines = []

        # Header
        lines.append(f"# TrendPulse Research Report")
        lines.append("")
        lines.append(f"**Query:** {report.query}")
        lines.append(f"**Items:** {report.total_items} | **Sources:** {', '.join(report.sources_used)}")
        lines.append(f"**Generated:** {report.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # Summary
        if report.summary:
            lines.append("## AI Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        # Items
        lines.append("## Trending Items")
        lines.append("")

        for i, item in enumerate(report.items, 1):
            source_emoji = self._source_emoji(item.source.value)
            lines.append(
                f"### {i}. {source_emoji} {item.title}"
            )
            lines.append("")
            if item.description:
                lines.append(f"> {item.description[:200]}")
                lines.append("")

            meta_parts = []
            if item.score:
                meta_parts.append(f"Score: **{item.display_score}**")
            if item.comment_count:
                meta_parts.append(f"Comments: {item.comment_count}")
            if item.author:
                meta_parts.append(f"Author: {item.author}")
            if item.language:
                meta_parts.append(f"Language: `{item.language}`")

            if meta_parts:
                lines.append(f"*{' | '.join(meta_parts)}*")
                lines.append("")

            lines.append(f"- [View Original]({item.url})")
            if item.tags:
                lines.append(f"- Tags: {', '.join(f'`{t}`' for t in item.tags[:5])}")
            lines.append("")

        # Key Patterns
        if report.key_patterns:
            lines.append("## Key Patterns")
            lines.append("")
            for pattern in report.key_patterns:
                lines.append(f"- {pattern}")
            lines.append("")

        # Footer
        breakdown = report.source_breakdown
        parts = [f"`{k}`: {v}" for k, v in sorted(breakdown.items())]
        lines.append("---")
        lines.append(f"*Source Breakdown: {', '.join(parts)}*")
        lines.append("*Powered by TrendPulse-CLI v1.0.0*")

        return "\n".join(lines)

    def format_items(self, items: list) -> str:
        """Format a list of trend items as Markdown."""
        lines = ["| # | Source | Score | Title | URL |"]
        lines.append("|---|--------|-------|-------|-----|")
        for i, item in enumerate(items, 1):
            title = item.title[:50] + "..." if len(item.title) > 50 else item.title
            lines.append(
                f"| {i} | {item.source.value} | {item.display_score} "
                f"| {title} | [Link]({item.url}) |"
            )
        return "\n".join(lines)

    def _source_emoji(self, source: str) -> str:
        """Get emoji for source type."""
        emoji_map = {
            "github": "🐙",
            "hackernews": "📰",
            "reddit": "🔴",
            "producthunt": "🚀",
            "zhihu": "💡",
            "weibo": "🔥",
            "bilibili": "📺",
            "techcrunch": "💻",
            "devto": "👨‍💻",
        }
        return emoji_map.get(source, "📌")
