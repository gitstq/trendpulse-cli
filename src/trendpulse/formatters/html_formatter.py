#!/usr/bin/env python3
"""
HTML formatter for TrendPulse output.
Generates self-contained, dark-mode HTML reports.
"""

from typing import Optional
from datetime import datetime

from ..core.models import TrendItem, ResearchReport


class HTMLFormatter:
    """Format output as self-contained HTML."""

    def __init__(self, compact: bool = False):
        self.compact = compact

    def format_report(self, report: ResearchReport) -> str:
        """Format a full research report as HTML."""
        items_html = ""
        for i, item in enumerate(report.items, 1):
            items_html += self._item_card(item, i)

        summary_html = ""
        if report.summary:
            summary_html = f"""
            <div class="section">
                <h2>AI Summary</h2>
                <div class="summary">{self._escape(report.summary)}</div>
            </div>
            """

        patterns_html = ""
        if report.key_patterns:
            patterns_html = """
            <div class="section">
                <h2>Key Patterns</h2>
                <ul class="patterns">
            """
            for p in report.key_patterns:
                patterns_html += f"<li>{self._escape(p)}</li>"
            patterns_html += "</ul></div>"

        breakdown = report.source_breakdown
        breakdown_html = " | ".join(
            f"<span class='badge'>{k}: {v}</span>" for k, v in sorted(breakdown.items())
        )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TrendPulse Report: {self._escape(report.query)}</title>
    <style>
        :root {{
            --bg: #0d1117; --surface: #161b22; --border: #30363d;
            --text: #c9d1d9; --text-muted: #8b949e; --accent: #58a6ff;
            --green: #3fb950; --orange: #d29922; --red: #f85149;
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            background: var(--bg); color: var(--text); line-height: 1.6;
            max-width: 960px; margin: 0 auto; padding: 2rem;
        }}
        .header {{
            border-bottom: 1px solid var(--border); padding-bottom: 1.5rem; margin-bottom: 2rem;
        }}
        .header h1 {{ font-size: 1.5rem; color: var(--accent); }}
        .header .meta {{ color: var(--text-muted); font-size: 0.9rem; margin-top: 0.5rem; }}
        .section {{ margin-bottom: 2rem; }}
        .section h2 {{
            font-size: 1.2rem; color: var(--text); margin-bottom: 1rem;
            padding-bottom: 0.5rem; border-bottom: 1px solid var(--border);
        }}
        .summary {{
            background: var(--surface); padding: 1rem; border-radius: 8px;
            border-left: 3px solid var(--accent); white-space: pre-wrap;
        }}
        .item {{
            background: var(--surface); border: 1px solid var(--border);
            border-radius: 8px; padding: 1rem; margin-bottom: 0.75rem;
            transition: border-color 0.2s;
        }}
        .item:hover {{ border-color: var(--accent); }}
        .item-header {{ display: flex; align-items: center; gap: 0.75rem; }}
        .item-rank {{
            color: var(--text-muted); font-size: 0.85rem; min-width: 2rem;
        }}
        .item-title {{ font-weight: 600; color: var(--text); flex: 1; }}
        .item-title a {{ color: var(--accent); text-decoration: none; }}
        .item-title a:hover {{ text-decoration: underline; }}
        .item-score {{
            background: var(--bg); padding: 0.2rem 0.6rem; border-radius: 12px;
            font-size: 0.8rem; color: var(--orange); font-weight: 600;
        }}
        .item-desc {{
            color: var(--text-muted); font-size: 0.9rem; margin-top: 0.5rem;
            padding-left: 2.75rem;
        }}
        .item-meta {{
            display: flex; gap: 1rem; margin-top: 0.5rem;
            padding-left: 2.75rem; font-size: 0.8rem; color: var(--text-muted);
        }}
        .badge {{
            background: var(--surface); border: 1px solid var(--border);
            padding: 0.15rem 0.5rem; border-radius: 12px; font-size: 0.8rem;
        }}
        .source-badge {{
            background: var(--bg); padding: 0.15rem 0.5rem; border-radius: 12px;
            font-size: 0.75rem; color: var(--green); border: 1px solid var(--border);
        }}
        .patterns {{ list-style: none; padding: 0; }}
        .patterns li {{
            padding: 0.5rem 0; padding-left: 1.5rem; position: relative;
        }}
        .patterns li::before {{
            content: "▸"; position: absolute; left: 0; color: var(--accent);
        }}
        .footer {{
            border-top: 1px solid var(--border); padding-top: 1.5rem;
            margin-top: 2rem; color: var(--text-muted); font-size: 0.85rem;
            text-align: center;
        }}
        @media print {{
            body {{ background: white; color: black; }}
            .item {{ border-color: #ddd; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>TrendPulse Research Report</h1>
        <div class="meta">
            <strong>Query:</strong> {self._escape(report.query)} |
            <strong>Items:</strong> {report.total_items} |
            <strong>Sources:</strong> {', '.join(report.sources_used)} |
            <strong>Generated:</strong> {report.created_at.strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>

    {summary_html}

    <div class="section">
        <h2>Trending Items ({report.total_items})</h2>
        {items_html}
    </div>

    {patterns_html}

    <div class="footer">
        <p>Source Breakdown: {breakdown_html}</p>
        <p>Powered by TrendPulse-CLI v1.0.0</p>
    </div>
</body>
</html>"""
        return html

    def format_items(self, items: list) -> str:
        """Format items as HTML list."""
        parts = ["<ul>"]
        for item in items:
            parts.append(
                f'<li><a href="{self._escape(item.url)}">{self._escape(item.title)}</a>'
                f' <span class="badge">{item.display_score}</span></li>'
            )
        parts.append("</ul>")
        return "\n".join(parts)

    def _item_card(self, item: TrendItem, rank: int) -> str:
        """Generate HTML card for a single item."""
        desc = ""
        if item.description:
            desc = f'<div class="item-desc">{self._escape(item.description[:200])}</div>'

        meta_parts = []
        if item.author:
            meta_parts.append(f"by {self._escape(item.author)}")
        if item.language:
            meta_parts.append(item.language)
        if item.comment_count:
            meta_parts.append(f"{item.comment_count} comments")

        meta_html = ""
        if meta_parts:
            meta_html = f'<div class="item-meta">{", ".join(meta_parts)}</div>'

        tags_html = ""
        if item.tags:
            tags_html = " ".join(
                f'<span class="badge">{self._escape(t)}</span>' for t in item.tags[:5]
            )

        return f"""
        <div class="item">
            <div class="item-header">
                <span class="item-rank">#{rank}</span>
                <span class="source-badge">{item.source.value}</span>
                <span class="item-title">
                    <a href="{self._escape(item.url)}" target="_blank">{self._escape(item.title)}</a>
                </span>
                <span class="item-score">{item.display_score}</span>
            </div>
            {desc}
            {meta_html}
            <div style="margin-top:0.5rem;padding-left:2.75rem">{tags_html}</div>
        </div>"""

    def _escape(self, text: str) -> str:
        """Escape HTML special characters."""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
