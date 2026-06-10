#!/usr/bin/env python3
"""
Configuration management for TrendPulse-CLI.
"""

import json
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional


DEFAULT_CONFIG_DIR = Path.home() / ".config" / "trendpulse"
DEFAULT_DB_PATH = Path.home() / ".local" / "share" / "trendpulse" / "trends.db"
DEFAULT_CACHE_DIR = Path.home() / ".cache" / "trendpulse"


@dataclass
class SourceConfig:
    """Configuration for a single data source."""
    enabled: bool = True
    timeout: int = 30
    max_items: int = 20
    extra: dict = field(default_factory=dict)


@dataclass
class OllamaConfig:
    """Configuration for local LLM via Ollama."""
    enabled: bool = False
    base_url: str = "http://localhost:11434"
    model: str = "llama3"
    timeout: int = 120


@dataclass
class OutputConfig:
    """Configuration for output formatting."""
    format: str = "rich"  # rich, json, markdown, html
    color: bool = True
    compact: bool = False
    language: str = "en"  # en, zh-CN, zh-TW, ja


@dataclass
class TrendPulseConfig:
    """Main configuration for TrendPulse-CLI."""
    sources: Dict[str, SourceConfig] = field(default_factory=dict)
    ollama: OllamaConfig = field(default_factory=OllamaConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    db_path: Path = field(default=DEFAULT_DB_PATH)
    cache_dir: Path = field(default=DEFAULT_CACHE_DIR)
    cache_ttl: int = 3600  # 1 hour cache TTL
    proxy: str = ""
    user_agent: str = "TrendPulse-CLI/1.0.0"

    def __post_init__(self):
        """Initialize default source configs."""
        all_sources = [
            "github", "hackernews", "producthunt", "reddit",
            "zhihu", "weibo", "bilibili", "techcrunch", "devto"
        ]
        for src in all_sources:
            if src not in self.sources:
                self.sources[src] = SourceConfig()

    @classmethod
    def load(cls, config_path: Optional[Path] = None) -> "TrendPulseConfig":
        """Load configuration from file."""
        if config_path is None:
            config_path = DEFAULT_CONFIG_DIR / "config.json"

        config = cls()

        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                # Parse sources
                for name, src_data in data.get("sources", {}).items():
                    config.sources[name] = SourceConfig(
                        enabled=src_data.get("enabled", True),
                        timeout=src_data.get("timeout", 30),
                        max_items=src_data.get("max_items", 20),
                        extra=src_data.get("extra", {}),
                    )

                # Parse Ollama config
                ollama_data = data.get("ollama", {})
                config.ollama = OllamaConfig(
                    enabled=ollama_data.get("enabled", False),
                    base_url=ollama_data.get("base_url", "http://localhost:11434"),
                    model=ollama_data.get("model", "llama3"),
                    timeout=ollama_data.get("timeout", 120),
                )

                # Parse output config
                output_data = data.get("output", {})
                config.output = OutputConfig(
                    format=output_data.get("format", "rich"),
                    color=output_data.get("color", True),
                    compact=output_data.get("compact", False),
                    language=output_data.get("language", "en"),
                )

                config.proxy = data.get("proxy", "")
                config.cache_ttl = data.get("cache_ttl", 3600)
                config.user_agent = data.get("user_agent", "TrendPulse-CLI/1.0.0")

            except (json.JSONDecodeError, KeyError) as e:
                pass  # Use defaults on parse error

        return config

    def save(self, config_path: Optional[Path] = None):
        """Save configuration to file."""
        if config_path is None:
            config_path = DEFAULT_CONFIG_DIR / "config.json"

        config_path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "sources": {
                name: {
                    "enabled": src.enabled,
                    "timeout": src.timeout,
                    "max_items": src.max_items,
                    "extra": src.extra,
                }
                for name, src in self.sources.items()
            },
            "ollama": {
                "enabled": self.ollama.enabled,
                "base_url": self.ollama.base_url,
                "model": self.ollama.model,
                "timeout": self.ollama.timeout,
            },
            "output": {
                "format": self.output.format,
                "color": self.output.color,
                "compact": self.output.compact,
                "language": self.output.language,
            },
            "proxy": self.proxy,
            "cache_ttl": self.cache_ttl,
            "user_agent": self.user_agent,
        }

        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def ensure_dirs(self):
        """Ensure all required directories exist."""
        DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
