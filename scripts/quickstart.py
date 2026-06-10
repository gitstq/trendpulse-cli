#!/usr/bin/env python3
"""
TrendPulse-CLI - Quick Start Script
Run this to verify the installation and test basic functionality.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from trendpulse import __version__
from trendpulse.core.config import TrendPulseConfig
from trendpulse.core.models import TrendItem, SourceType, ContentType


def main():
    print("=" * 60)
    print(f"  TrendPulse-CLI v{__version__}")
    print("  Quick Start Verification")
    print("=" * 60)
    print()

    # Check Python version
    print(f"  Python version: {sys.version.split()[0]}")
    py_ok = sys.version_info >= (3, 9)
    print(f"  Python >= 3.9: {'OK' if py_ok else 'FAIL'}")
    print()

    # Check dependencies
    deps = ["requests", "bs4"]
    for dep in deps:
        try:
            __import__(dep)
            print(f"  {dep}: installed")
        except ImportError:
            print(f"  {dep}: NOT installed (run: pip install {dep})")
    print()

    # Check config
    config = TrendPulseConfig.load()
    config.ensure_dirs()
    print(f"  Config dir: {config.db_path.parent}")
    print(f"  Cache dir: {config.cache_dir}")
    print(f"  Enabled sources: {sum(1 for s in config.sources.values() if s.enabled)}/{len(config.sources)}")
    print()

    # Test model creation
    item = TrendItem(
        title="Test",
        url="https://example.com",
        source=SourceType.GITHUB,
        content_type=ContentType.REPOSITORY,
        score=1234,
    )
    print(f"  Model test: {item.display_score} (expected: 1.2k)")
    print()

    # Run tests
    print("  Running unit tests...")
    test_dir = os.path.join(os.path.dirname(__file__), "tests")
    for test_file in sorted(os.listdir(test_dir)):
        if test_file.startswith("test_") and test_file.endswith(".py"):
            result = os.system(f"{sys.executable} {os.path.join(test_dir, test_file)}")
            if result != 0:
                print(f"  {test_file}: FAILED")
            else:
                print(f"  {test_file}: PASSED")
    print()

    print("=" * 60)
    print("  Quick start complete!")
    print("  Usage: python -m trendpulse.cli trend")
    print("         python -m trendpulse.cli research 'AI tools'")
    print("         python -m trendpulse.cli sources")
    print("=" * 60)


if __name__ == "__main__":
    main()
