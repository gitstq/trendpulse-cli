#!/usr/bin/env python3
"""
Ollama local LLM integration for AI-powered summarization.
"""

import json
from typing import Optional

from ..core.config import OllamaConfig
from ..core.client import CachedHTTPClient
from ..core.models import ResearchReport


class OllamaSummarizer:
    """Summarize research reports using local Ollama LLM."""

    def __init__(self, config: OllamaConfig):
        self.config = config
        self.client = CachedHTTPClient.__new__(CachedHTTPClient)
        import requests
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        self.client.session = requests.Session()
        retry = Retry(total=2, backoff_factor=1)
        adapter = HTTPAdapter(max_retries=retry)
        self.client.session.mount("http://", adapter)
        self.client.session.mount("https://", adapter)

    def is_available(self) -> bool:
        """Check if Ollama server is running."""
        try:
            resp = self.client.session.get(
                f"{self.config.base_url}/api/tags",
                timeout=5,
            )
            return resp.status_code == 200
        except Exception:
            return False

    def list_models(self) -> list:
        """List available Ollama models."""
        try:
            resp = self.client.session.get(
                f"{self.config.base_url}/api/tags",
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                return [m.get("name", "") for m in data.get("models", [])]
        except Exception:
            pass
        return []

    def summarize(self, report: ResearchReport, language: str = "en") -> str:
        """
        Generate an AI summary of the research report.

        Args:
            report: The research report to summarize.
            language: Output language ('en', 'zh-CN', 'zh-TW', 'ja').

        Returns:
            AI-generated summary string.
        """
        if not self.config.enabled:
            return ""

        # Build context from report items
        context_parts = []
        for i, item in enumerate(report.items[:20], 1):
            context_parts.append(
                f"{i}. [{item.source.value}] {item.title}"
                f" (score: {item.display_score})"
            )
            if item.description:
                context_parts.append(f"   {item.description[:150]}")

        context = "\n".join(context_parts)

        lang_map = {
            "en": "English",
            "zh-CN": "Simplified Chinese",
            "zh-TW": "Traditional Chinese",
            "ja": "Japanese",
        }

        prompt = f"""You are a research analyst. Based on the following trending items about "{report.query}", provide a concise but insightful summary.

## Trending Data:
{context}

## Instructions:
- Write the summary in {lang_map.get(language, 'English')}
- Identify 3-5 key patterns or trends
- Highlight the most significant findings
- Keep the summary under 300 words
- Use bullet points for key patterns

## Summary:"""

        try:
            resp = self.client.session.post(
                f"{self.config.base_url}/api/generate",
                json={
                    "model": self.config.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 1024,
                    },
                },
                timeout=self.config.timeout,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("response", "").strip()
        except Exception:
            pass

        return ""

    def close(self):
        """Close the session."""
        self.client.session.close()
