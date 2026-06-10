#!/usr/bin/env python3
"""Tests for TrendPulse-CLI configuration."""

import sys
import os
import tempfile
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from pathlib import Path
from trendpulse.core.config import TrendPulseConfig, SourceConfig, OllamaConfig, OutputConfig


def test_default_config():
    """Test default configuration creation."""
    config = TrendPulseConfig()

    assert len(config.sources) == 9
    assert all(src.enabled for src in config.sources.values())
    assert config.ollama.enabled is False
    assert config.ollama.model == "llama3"
    assert config.output.format == "rich"
    assert config.output.language == "en"
    assert config.cache_ttl == 3600
    print("  test_default_config: PASSED")


def test_config_save_and_load():
    """Test configuration save and load roundtrip."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.json"

        config = TrendPulseConfig()
        config.output.format = "markdown"
        config.output.language = "zh-CN"
        config.ollama.enabled = True
        config.ollama.model = "qwen2"
        config.proxy = "http://127.0.0.1:7890"
        config.sources["reddit"].enabled = False

        config.save(config_path)

        loaded = TrendPulseConfig.load(config_path)

        assert loaded.output.format == "markdown"
        assert loaded.output.language == "zh-CN"
        assert loaded.ollama.enabled is True
        assert loaded.ollama.model == "qwen2"
        assert loaded.proxy == "http://127.0.0.1:7890"
        assert loaded.sources["reddit"].enabled is False
        assert loaded.sources["github"].enabled is True
    print("  test_config_save_and_load: PASSED")


def test_config_load_missing_file():
    """Test loading config from missing file returns defaults."""
    config = TrendPulseConfig.load(Path("/nonexistent/config.json"))
    assert config.output.format == "rich"
    assert config.ollama.enabled is False
    print("  test_config_load_missing_file: PASSED")


def test_config_ensure_dirs():
    """Test directory creation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = TrendPulseConfig()
        config.db_path = Path(tmpdir) / "data" / "trends.db"
        config.cache_dir = Path(tmpdir) / "cache"
        config.ensure_dirs()

        assert config.db_path.parent.exists()
        assert config.cache_dir.exists()
    print("  test_config_ensure_dirs: PASSED")


def test_source_config():
    """Test SourceConfig dataclass."""
    src = SourceConfig(enabled=False, timeout=60, max_items=50)
    assert src.enabled is False
    assert src.timeout == 60
    assert src.max_items == 50
    assert src.extra == {}
    print("  test_source_config: PASSED")


if __name__ == "__main__":
    print("Running TrendPulse-CLI config tests...")
    print()
    test_default_config()
    test_config_save_and_load()
    test_config_load_missing_file()
    test_config_ensure_dirs()
    test_source_config()
    print()
    print("All config tests passed!")
