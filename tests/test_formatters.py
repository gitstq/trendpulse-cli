#!/usr/bin/env python3
"""Tests for TrendPulse-CLI formatters."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from datetime import datetime

from trendpulse.core.models import TrendItem, ResearchReport, SourceType, ContentType
from trendpulse.formatters.rich_formatter import RichFormatter
from trendpulse.formatters.markdown_formatter import MarkdownFormatter
from trendpulse.formatters.json_formatter import JSONFormatter
from trendpulse.formatters.html_formatter import HTMLFormatter


def _make_report():
    """Create a test report."""
    items = [
        TrendItem(
            title="Test Repo Alpha",
            url="https://github.com/test/alpha",
            source=SourceType.GITHUB,
            content_type=ContentType.REPOSITORY,
            description="A great test repository",
            score=1200,
            comment_count=30,
            author="dev1",
            language="Python",
            tags=["python", "ml"],
        ),
        TrendItem(
            title="Amazing AI Tool",
            url="https://news.ycombinator.com/item?id=12345",
            source=SourceType.HACKERNEWS,
            content_type=ContentType.ARTICLE,
            description="An amazing AI tool for developers",
            score=850,
            comment_count=156,
            author="hacker42",
            tags=["ai", "tools"],
        ),
    ]
    return ResearchReport(
        query="AI tools",
        items=items,
        summary="AI tools are trending with strong community interest.",
        key_patterns=["AI tool adoption is accelerating", "Open source AI dominates"],
        sources_used=["github", "hackernews"],
        created_at=datetime(2026, 6, 10, 12, 0, 0),
    )


def test_rich_formatter():
    """Test RichFormatter output."""
    formatter = RichFormatter()
    report = _make_report()
    output = formatter.format_report(report)

    assert "TrendPulse Research Report" in output
    assert "AI tools" in output
    assert "Test Repo Alpha" in output
    assert "Amazing AI Tool" in output
    assert "1.2k" in output
    assert "850" in output
    assert "Key Patterns" in output
    print("  test_rich_formatter: PASSED")


def test_markdown_formatter():
    """Test MarkdownFormatter output."""
    formatter = MarkdownFormatter()
    report = _make_report()
    output = formatter.format_report(report)

    assert "# TrendPulse Research Report" in output
    assert "## AI Summary" in output
    assert "## Trending Items" in output
    assert "Test Repo Alpha" in output
    assert "[View Original](https://github.com/test/alpha)" in output
    assert "## Key Patterns" in output
    assert "🐙" in output
    print("  test_markdown_formatter: PASSED")


def test_json_formatter():
    """Test JSONFormatter output."""
    formatter = JSONFormatter()
    report = _make_report()
    output = formatter.format_report(report)

    import json
    data = json.loads(output)
    assert data["query"] == "AI tools"
    assert data["total_items"] == 2
    assert len(data["items"]) == 2
    assert data["items"][0]["title"] == "Test Repo Alpha"
    assert data["items"][0]["source"] == "github"
    assert data["items"][0]["display_score"] == "1.2k"
    assert data["summary"] == "AI tools are trending with strong community interest."
    print("  test_json_formatter: PASSED")


def test_html_formatter():
    """Test HTMLFormatter output."""
    formatter = HTMLFormatter()
    report = _make_report()
    output = formatter.format_report(report)

    assert "<!DOCTYPE html>" in output
    assert "TrendPulse Research Report" in output
    assert "Test Repo Alpha" in output
    assert "https://github.com/test/alpha" in output
    assert "AI Summary" in output
    assert "1.2k" in output
    assert "</html>" in output
    # Check dark mode CSS
    assert "--bg: #0d1117" in output
    print("  test_html_formatter: PASSED")


def test_json_formatter_compact():
    """Test JSONFormatter compact mode."""
    formatter = JSONFormatter(compact=True)
    report = _make_report()
    output = formatter.format_report(report)

    import json
    data = json.loads(output)
    assert data["query"] == "AI tools"
    # Compact mode should have no indentation
    assert output.count("\n") < 50
    print("  test_json_formatter_compact: PASSED")


if __name__ == "__main__":
    print("Running TrendPulse-CLI formatter tests...")
    print()
    test_rich_formatter()
    test_markdown_formatter()
    test_json_formatter()
    test_html_formatter()
    test_json_formatter_compact()
    print()
    print("All formatter tests passed!")
