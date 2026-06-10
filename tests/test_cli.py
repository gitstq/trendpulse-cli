#!/usr/bin/env python3
"""Tests for TrendPulse-CLI CLI argument parsing."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from trendpulse.cli import parse_sources, SOURCE_MAP


def test_parse_sources():
    """Test source name parsing."""
    sources = parse_sources(["github", "hn", "reddit"])
    assert len(sources) == 3
    assert sources[0].value == "github"
    assert sources[1].value == "hackernews"
    assert sources[2].value == "reddit"
    print("  test_parse_sources: PASSED")


def test_parse_sources_unknown():
    """Test parsing with unknown source names."""
    sources = parse_sources(["github", "unknown_source", "weibo"])
    assert len(sources) == 2
    assert sources[0].value == "github"
    assert sources[1].value == "weibo"
    print("  test_parse_sources_unknown: PASSED")


def test_parse_sources_empty():
    """Test parsing empty source list."""
    sources = parse_sources([])
    assert sources is None
    print("  test_parse_sources_empty: PASSED")


def test_source_map_aliases():
    """Test source name aliases."""
    assert SOURCE_MAP["gh"].value == "github"
    assert SOURCE_MAP["hn"].value == "hackernews"
    assert SOURCE_MAP["ph"].value == "producthunt"
    assert SOURCE_MAP["tc"].value == "techcrunch"
    assert SOURCE_MAP["dev"].value == "devto"
    print("  test_source_map_aliases: PASSED")


if __name__ == "__main__":
    print("Running TrendPulse-CLI CLI tests...")
    print()
    test_parse_sources()
    test_parse_sources_unknown()
    test_parse_sources_empty()
    test_source_map_aliases()
    print()
    print("All CLI tests passed!")
