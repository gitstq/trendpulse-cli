#!/usr/bin/env python3
"""
Trend aggregation engine.
Orchestrates fetching from multiple sources and compiling research reports.
"""

import concurrent.futures
from typing import Dict, List, Optional
from datetime import datetime

from ..core.models import TrendItem, ResearchReport, SourceType
from ..core.config import TrendPulseConfig
from ..core.client import CachedHTTPClient
from ..sources.github import GitHubSource
from ..sources.hackernews import HackerNewsSource
from ..sources.reddit import RedditSource
from ..sources.producthunt import ProductHuntSource
from ..sources.zhihu import ZhihuSource
from ..sources.weibo import WeiboSource
from ..sources.bilibili import BilibiliSource
from ..sources.techcrunch import TechCrunchSource
from ..sources.devto import DevToSource


# Source registry: maps source_type to its fetcher class
SOURCE_REGISTRY = {
    SourceType.GITHUB: GitHubSource,
    SourceType.HACKERNEWS: HackerNewsSource,
    SourceType.REDDIT: RedditSource,
    SourceType.PRODUCTHUNT: ProductHuntSource,
    SourceType.ZHIHU: ZhihuSource,
    SourceType.WEIBO: WeiboSource,
    SourceType.BILIBILI: BilibiliSource,
    SourceType.TECHCRUNCH: TechCrunchSource,
    SourceType.DEVTO: DevToSource,
}


class TrendAggregator:
    """Main aggregation engine that coordinates multi-source fetching."""

    def __init__(self, config: Optional[TrendPulseConfig] = None):
        self.config = config or TrendPulseConfig()
        self.config.ensure_dirs()
        self.client = CachedHTTPClient(self.config)
        self._sources: Dict[SourceType, object] = {}

    def _get_source(self, source_type: SourceType):
        """Get or create a source fetcher instance."""
        if source_type not in self._sources:
            source_cls = SOURCE_REGISTRY.get(source_type)
            if source_cls:
                src_config = self.config.sources.get(source_type.value)
                self._sources[source_type] = source_cls(src_config, self.client)
        return self._sources.get(source_type)

    def fetch_source(
        self,
        source_type: SourceType,
        query: Optional[str] = None,
        **kwargs,
    ) -> List[TrendItem]:
        """
        Fetch items from a single source.

        Args:
            source_type: The source to fetch from.
            query: Optional search query.
            **kwargs: Source-specific parameters.

        Returns:
            List of TrendItem objects.
        """
        source = self._get_source(source_type)
        if not source:
            return []

        src_config = self.config.sources.get(source_type.value)
        if src_config and not src_config.enabled:
            return []

        try:
            return source.fetch(query=query, **kwargs)
        except Exception as e:
            return []

    def fetch_all(
        self,
        query: Optional[str] = None,
        sources: Optional[List[SourceType]] = None,
        **kwargs,
    ) -> List[TrendItem]:
        """
        Fetch items from all enabled sources concurrently.

        Args:
            query: Optional search query (passed to all sources).
            sources: Specific sources to fetch. None = all enabled.
            **kwargs: Additional parameters.

        Returns:
            Combined and deduplicated list of TrendItem objects.
        """
        if sources is None:
            sources = [
                st for st in SourceType
                if self.config.sources.get(st.value, SourceConfig()).enabled
            ]

        all_items = []
        with concurrent.futures.ThreadPoolExecutor(
            max_workers=min(len(sources), 5)
        ) as executor:
            future_map = {}
            for st in sources:
                future = executor.submit(self.fetch_source, st, query, **kwargs)
                future_map[future] = st

            for future in concurrent.futures.as_completed(future_map):
                try:
                    items = future.result()
                    all_items.extend(items)
                except Exception:
                    pass

        # Deduplicate by URL
        seen_urls = set()
        unique_items = []
        for item in all_items:
            if item.url not in seen_urls:
                seen_urls.add(item.url)
                unique_items.append(item)

        # Sort by score descending
        unique_items.sort(key=lambda x: x.score, reverse=True)
        return unique_items

    def research(
        self,
        query: str,
        sources: Optional[List[SourceType]] = None,
        max_items: int = 50,
        **kwargs,
    ) -> ResearchReport:
        """
        Perform a full research cycle: fetch + compile report.

        Args:
            query: Research topic/query.
            sources: Specific sources to use. None = all enabled.
            max_items: Maximum items in the report.
            **kwargs: Additional parameters.

        Returns:
            A compiled ResearchReport.
        """
        items = self.fetch_all(query=query, sources=sources, **kwargs)
        items = items[:max_items]

        sources_used = list(set(item.source.value for item in items))

        report = ResearchReport(
            query=query,
            items=items,
            sources_used=sources_used,
            created_at=datetime.now(),
        )

        return report

    def close(self):
        """Clean up resources."""
        self.client.close()
