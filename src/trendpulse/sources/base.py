#!/usr/bin/env python3
"""
Base class for all data source fetchers.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from ..core.models import TrendItem, SourceType
from ..core.config import SourceConfig
from ..core.client import CachedHTTPClient


class BaseSource(ABC):
    """Abstract base class for data source fetchers."""

    source_type: SourceType
    name: str
    description: str = ""

    def __init__(self, config: SourceConfig, client: CachedHTTPClient):
        self.config = config
        self.client = client

    @abstractmethod
    def fetch(self, query: Optional[str] = None, **kwargs) -> List[TrendItem]:
        """
        Fetch trend items from this source.

        Args:
            query: Optional search query to filter results.
            **kwargs: Additional source-specific parameters.

        Returns:
            List of TrendItem objects.
        """
        ...

    def _make_item(
        self,
        title: str,
        url: str,
        content_type,
        description: str = "",
        score: int = 0,
        comment_count: int = 0,
        author: str = "",
        language: str = "",
        tags: Optional[list] = None,
        **extra,
    ) -> TrendItem:
        """Helper to create a TrendItem with source info pre-filled."""
        return TrendItem(
            title=title,
            url=url,
            source=self.source_type,
            content_type=content_type,
            description=description,
            score=score,
            comment_count=comment_count,
            author=author,
            language=language,
            tags=tags or [],
            extra=extra,
        )
