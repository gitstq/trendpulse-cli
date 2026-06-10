#!/usr/bin/env python3
"""
Core package initialization.
"""

from .models import TrendItem, ResearchReport, SourceType, ContentType
from .config import TrendPulseConfig, SourceConfig
from .client import CachedHTTPClient

__all__ = [
    "TrendItem", "ResearchReport", "SourceType", "ContentType",
    "TrendPulseConfig", "SourceConfig", "CachedHTTPClient",
]
