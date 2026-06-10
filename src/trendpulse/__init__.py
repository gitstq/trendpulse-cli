#!/usr/bin/env python3
"""
TrendPulse-CLI - Lightweight Terminal Multi-Source Trend Aggregation & Intelligent Research Engine

A zero-API-key, standalone CLI tool that aggregates trends from GitHub Trending,
Hacker News, Product Hunt, Reddit, Zhihu, Weibo, Bilibili, and more — with
optional local LLM summarization via Ollama.
"""

__version__ = "1.0.0"
__author__ = "TrendPulse Contributors"

from .core.models import TrendItem, ResearchReport, SourceType, ContentType
from .core.config import TrendPulseConfig, SourceConfig
from .core.client import CachedHTTPClient

__all__ = [
    "TrendItem", "ResearchReport", "SourceType", "ContentType",
    "TrendPulseConfig", "SourceConfig", "CachedHTTPClient",
]
