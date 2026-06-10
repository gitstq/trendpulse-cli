#!/usr/bin/env python3
"""
HTTP client with caching and proxy support for TrendPulse-CLI.
"""

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .config import TrendPulseConfig


class CachedHTTPClient:
    """HTTP client with built-in caching, proxy support, and retry logic."""

    def __init__(self, config: TrendPulseConfig):
        self.config = config
        self.cache_dir = config.cache_dir
        self.cache_ttl = config.cache_ttl
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.session.headers.update({
            "User-Agent": config.user_agent,
            "Accept": "application/json, text/html, */*",
            "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
        })

        if config.proxy:
            self.session.proxies = {
                "http": config.proxy,
                "https": config.proxy,
            }

    def _cache_key(self, url: str) -> str:
        """Generate a cache key from URL."""
        return hashlib.md5(url.encode()).hexdigest()

    def _cache_path(self, url: str) -> Path:
        """Get cache file path for URL."""
        return self.cache_dir / f"{self._cache_key(url)}.json"

    def _get_cached(self, url: str) -> Optional[Dict[str, Any]]:
        """Get cached response if still valid."""
        cache_file = self._cache_path(url)
        if cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                if time.time() - cached.get("timestamp", 0) < self.cache_ttl:
                    return cached.get("data")
                cache_file.unlink()
            except (json.JSONDecodeError, KeyError):
                cache_file.unlink(missing_ok=True)
        return None

    def _set_cached(self, url: str, data: Any):
        """Cache response data."""
        cache_file = self._cache_path(url)
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump({
                    "timestamp": time.time(),
                    "url": url,
                    "data": data,
                }, f, ensure_ascii=False, default=str)
        except (OSError, TypeError):
            pass

    def get(
        self,
        url: str,
        params: Optional[Dict] = None,
        headers: Optional[Dict] = None,
        timeout: Optional[int] = None,
        use_cache: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """Perform GET request with caching."""
        if use_cache:
            cached = self._get_cached(url)
            if cached is not None:
                return cached

        try:
            resp = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=timeout or 30,
            )
            resp.raise_for_status()

            # Try JSON first
            try:
                data = resp.json()
            except (json.JSONDecodeError, ValueError):
                data = {"_raw": resp.text, "_status": resp.status_code}

            if use_cache:
                self._set_cached(url, data)

            return data

        except requests.RequestException:
            return None

    def get_html(
        self,
        url: str,
        params: Optional[Dict] = None,
        headers: Optional[Dict] = None,
        timeout: Optional[int] = None,
        use_cache: bool = True,
    ) -> Optional[str]:
        """Perform GET request and return raw HTML."""
        if use_cache:
            cached = self._get_cached(url)
            if cached is not None and "_raw" in cached:
                return cached["_raw"]

        try:
            resp = self.session.get(
                url,
                params=params,
                headers=headers,
                timeout=timeout or 30,
            )
            resp.raise_for_status()

            if use_cache:
                self._set_cached(url, {"_raw": resp.text})

            return resp.text

        except requests.RequestException:
            return None

    def clear_cache(self):
        """Clear all cached responses."""
        for f in self.cache_dir.glob("*.json"):
            f.unlink(missing_ok=True)

    def close(self):
        """Close the HTTP session."""
        self.session.close()
