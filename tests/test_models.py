#!/usr/bin/env python3
"""Tests for TrendPulse-CLI core modules."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from trendpulse.core.models import TrendItem, ResearchReport, SourceType, ContentType


def test_trend_item_creation():
    """Test TrendItem dataclass creation."""
    item = TrendItem(
        title="Test Repository",
        url="https://github.com/test/repo",
        source=SourceType.GITHUB,
        content_type=ContentType.REPOSITORY,
        description="A test repository",
        score=1500,
        comment_count=42,
        author="testuser",
        language="Python",
        tags=["python", "ai"],
    )
    assert item.title == "Test Repository"
    assert item.source == SourceType.GITHUB
    assert item.content_type == ContentType.REPOSITORY
    assert item.display_score == "1.5k"
    assert item.score == 1500
    assert item.comment_count == 42
    assert item.author == "testuser"
    assert item.language == "Python"
    assert "python" in item.tags
    assert "ai" in item.tags
    print("  test_trend_item_creation: PASSED")


def test_trend_item_display_score():
    """Test display_score formatting."""
    item1 = TrendItem(title="t", url="u", source=SourceType.GITHUB, content_type=ContentType.REPOSITORY, score=500)
    assert item1.display_score == "500"

    item2 = TrendItem(title="t", url="u", source=SourceType.GITHUB, content_type=ContentType.REPOSITORY, score=1500)
    assert item2.display_score == "1.5k"

    item3 = TrendItem(title="t", url="u", source=SourceType.GITHUB, content_type=ContentType.REPOSITORY, score=25000)
    assert item3.display_score == "2.5w"

    item4 = TrendItem(title="t", url="u", source=SourceType.GITHUB, content_type=ContentType.REPOSITORY, score=0)
    assert item4.display_score == "0"
    print("  test_trend_item_display_score: PASSED")


def test_research_report():
    """Test ResearchReport dataclass."""
    items = [
        TrendItem(title=f"Item {i}", url=f"https://example.com/{i}",
                  source=SourceType.GITHUB, content_type=ContentType.REPOSITORY,
                  score=100 * i)
        for i in range(5)
    ]

    report = ResearchReport(
        query="AI tools",
        items=items,
        summary="A summary of AI tools trends.",
        key_patterns=["Pattern 1", "Pattern 2"],
        sources_used=["github", "hackernews"],
    )

    assert report.total_items == 5
    assert report.query == "AI tools"
    assert report.summary == "A summary of AI tools trends."
    assert len(report.key_patterns) == 2
    assert report.source_breakdown == {"github": 5}
    print("  test_research_report: PASSED")


def test_source_types():
    """Test SourceType enum."""
    assert SourceType.GITHUB.value == "github"
    assert SourceType.HACKERNEWS.value == "hackernews"
    assert SourceType.REDDIT.value == "reddit"
    assert SourceType.ZHIHU.value == "zhihu"
    assert SourceType.WEIBO.value == "weibo"
    assert SourceType.BILIBILI.value == "bilibili"
    assert SourceType.PRODUCTHUNT.value == "producthunt"
    assert SourceType.TECHCRUNCH.value == "techcrunch"
    assert SourceType.DEVTO.value == "devto"
    print("  test_source_types: PASSED")


def test_content_types():
    """Test ContentType enum."""
    assert ContentType.REPOSITORY.value == "repository"
    assert ContentType.ARTICLE.value == "article"
    assert ContentType.VIDEO.value == "video"
    assert ContentType.PRODUCT.value == "product"
    assert ContentType.DISCUSSION.value == "discussion"
    assert ContentType.NEWS.value == "news"
    print("  test_content_types: PASSED")


if __name__ == "__main__":
    print("Running TrendPulse-CLI tests...")
    print()
    test_trend_item_creation()
    test_trend_item_display_score()
    test_research_report()
    test_source_types()
    test_content_types()
    print()
    print("All tests passed!")
