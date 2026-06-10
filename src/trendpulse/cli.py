#!/usr/bin/env python3
"""
TrendPulse-CLI - Main CLI entry point.

Lightweight Terminal Multi-Source Trend Aggregation & Intelligent Research Engine.
Zero API keys required. Supports 9 data sources with optional local LLM summarization.
"""

import argparse
import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from trendpulse import TrendPulseConfig, SourceType
from trendpulse.core.aggregator import TrendAggregator
from trendpulse.core.ollama import OllamaSummarizer
from trendpulse.formatters import get_formatter


# Source name to enum mapping
SOURCE_MAP = {
    "github": SourceType.GITHUB,
    "gh": SourceType.GITHUB,
    "hackernews": SourceType.HACKERNEWS,
    "hn": SourceType.HACKERNEWS,
    "reddit": SourceType.REDDIT,
    "producthunt": SourceType.PRODUCTHUNT,
    "ph": SourceType.PRODUCTHUNT,
    "zhihu": SourceType.ZHIHU,
    "weibo": SourceType.WEIBO,
    "bilibili": SourceType.BILIBILI,
    "bilibili": SourceType.BILIBILI,
    "b站": SourceType.BILIBILI,
    "techcrunch": SourceType.TECHCRUNCH,
    "tc": SourceType.TECHCRUNCH,
    "devto": SourceType.DEVTO,
    "dev": SourceType.DEVTO,
}


def parse_sources(source_names: list) -> list:
    """Parse source names to SourceType list."""
    sources = []
    for name in source_names:
        st = SOURCE_MAP.get(name.lower())
        if st:
            sources.append(st)
        else:
            print(f"Warning: Unknown source '{name}'. Skipping.")
    return sources or None


def cmd_trend(args):
    """Handle 'trend' subcommand."""
    config = TrendPulseConfig.load()
    if args.proxy:
        config.proxy = args.proxy
    if args.language:
        config.output.language = args.language

    aggregator = TrendAggregator(config)

    try:
        if args.sources:
            sources = parse_sources(args.sources)
            items = aggregator.fetch_all(sources=sources)
        else:
            items = aggregator.fetch_all()

        formatter = get_formatter(args.format)
        output = formatter.format_items(items)
        print(output)

    finally:
        aggregator.close()


def cmd_research(args):
    """Handle 'research' subcommand."""
    config = TrendPulseConfig.load()
    if args.proxy:
        config.proxy = args.proxy
    if args.language:
        config.output.language = args.language

    aggregator = TrendAggregator(config)

    try:
        sources = parse_sources(args.sources) if args.sources else None
        report = aggregator.research(
            query=args.query,
            sources=sources,
            max_items=args.max_items,
        )

        # Optional Ollama summarization
        if args.summarize:
            config.ollama.enabled = True
            if args.model:
                config.ollama.model = args.model
            summarizer = OllamaSummarizer(config.ollama)
            try:
                if summarizer.is_available():
                    report.summary = summarizer.summarize(
                        report, language=config.output.language
                    )
                else:
                    print("Warning: Ollama server not available. Skipping summarization.")
            finally:
                summarizer.close()

        formatter = get_formatter(args.format)

        # Save to file if requested
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(formatter.format_report(report))
            print(f"Report saved to: {args.output}")
        else:
            print(formatter.format_report(report))

    finally:
        aggregator.close()


def cmd_config(args):
    """Handle 'config' subcommand."""
    config = TrendPulseConfig.load()
    config.ensure_dirs()

    if args.show:
        import json
        data = {
            "sources": {k: {"enabled": v.enabled} for k, v in config.sources.items()},
            "ollama": {
                "enabled": config.ollama.enabled,
                "model": config.ollama.model,
                "base_url": config.ollama.base_url,
            },
            "output": {
                "format": config.output.format,
                "language": config.output.language,
            },
            "proxy": config.proxy or "(none)",
            "cache_ttl": config.cache_ttl,
            "db_path": str(config.db_path),
        }
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return

    if args.reset:
        config = TrendPulseConfig()
        config.save()
        print("Configuration reset to defaults.")
        return

    # Apply settings
    if args.format:
        config.output.format = args.format
    if args.language:
        config.output.language = args.language
    if args.proxy is not None:
        config.proxy = args.proxy
    if args.model:
        config.ollama.enabled = True
        config.ollama.model = args.model
    if args.ollama_url:
        config.ollama.enabled = True
        config.ollama.base_url = args.ollama_url

    # Toggle sources
    if args.enable:
        for src in args.enable:
            if src in config.sources:
                config.sources[src].enabled = True
    if args.disable:
        for src in args.disable:
            if src in config.sources:
                config.sources[src].enabled = False

    config.save()
    print("Configuration updated successfully.")


def cmd_sources(args):
    """Handle 'sources' subcommand."""
    all_sources = [
        ("github", "GitHub Trending", "Trending repositories"),
        ("hackernews", "Hacker News", "Top tech stories"),
        ("reddit", "Reddit", "Popular tech posts"),
        ("producthunt", "Product Hunt", "New products"),
        ("zhihu", "Zhihu (知乎)", "Chinese Q&A hot topics"),
        ("weibo", "Weibo (微博)", "Chinese social media trends"),
        ("bilibili", "Bilibili (B站)", "Chinese video platform"),
        ("techcrunch", "TechCrunch", "Tech industry news"),
        ("devto", "DEV.to", "Developer community articles"),
    ]

    config = TrendPulseConfig.load()

    print("Available Data Sources:")
    print("=" * 60)
    for key, name, desc in all_sources:
        enabled = config.sources.get(key, TrendPulseConfig().sources[key]).enabled
        status = "ON " if enabled else "OFF"
        print(f"  [{status}] {key:<14} {name:<24} - {desc}")
    print()
    print("Usage: trendpulse trend --sources github,hn,reddit")


def cmd_version(args):
    """Handle 'version' subcommand."""
    from trendpulse import __version__
    print(f"TrendPulse-CLI v{__version__}")


def main():
    parser = argparse.ArgumentParser(
        prog="trendpulse",
        description=(
            "TrendPulse-CLI - Lightweight Terminal Multi-Source Trend "
            "Aggregation & Intelligent Research Engine"
        ),
    )
    parser.add_argument(
        "-v", "--version", action="store_true",
        help="Show version and exit",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # trend subcommand
    trend_parser = subparsers.add_parser(
        "trend", help="Fetch and display trending items",
    )
    trend_parser.add_argument(
        "-s", "--sources", nargs="+",
        help="Specific sources (e.g., github hn reddit zhihu weibo)",
    )
    trend_parser.add_argument(
        "-f", "--format", choices=["rich", "markdown", "json", "html"],
        default="rich", help="Output format (default: rich)",
    )
    trend_parser.add_argument(
        "--proxy", help="HTTP proxy URL",
    )
    trend_parser.add_argument(
        "--language", choices=["en", "zh-CN", "zh-TW", "ja"],
        help="Output language",
    )

    # research subcommand
    research_parser = subparsers.add_parser(
        "research", help="Deep research on a topic across all sources",
    )
    research_parser.add_argument(
        "query", help="Research topic or query",
    )
    research_parser.add_argument(
        "-s", "--sources", nargs="+",
        help="Specific sources to include",
    )
    research_parser.add_argument(
        "-m", "--max-items", type=int, default=50,
        help="Maximum items in report (default: 50)",
    )
    research_parser.add_argument(
        "-f", "--format", choices=["rich", "markdown", "json", "html"],
        default="rich", help="Output format (default: rich)",
    )
    research_parser.add_argument(
        "-o", "--output", help="Save report to file",
    )
    research_parser.add_argument(
        "--summarize", action="store_true",
        help="Generate AI summary using local Ollama",
    )
    research_parser.add_argument(
        "--model", help="Ollama model name (default: llama3)",
    )
    research_parser.add_argument(
        "--proxy", help="HTTP proxy URL",
    )
    research_parser.add_argument(
        "--language", choices=["en", "zh-CN", "zh-TW", "ja"],
        help="Output language",
    )

    # config subcommand
    config_parser = subparsers.add_parser(
        "config", help="Manage configuration",
    )
    config_parser.add_argument("--show", action="store_true", help="Show current config")
    config_parser.add_argument("--reset", action="store_true", help="Reset to defaults")
    config_parser.add_argument("--format", help="Set default output format")
    config_parser.add_argument("--language", help="Set default language")
    config_parser.add_argument("--proxy", help="Set HTTP proxy")
    config_parser.add_argument("--model", help="Set Ollama model and enable summarization")
    config_parser.add_argument("--ollama-url", help="Set Ollama server URL")
    config_parser.add_argument("--enable", nargs="+", help="Enable sources")
    config_parser.add_argument("--disable", nargs="+", help="Disable sources")

    # sources subcommand
    subparsers.add_parser("sources", help="List available data sources")

    # version subcommand
    subparsers.add_parser("version", help="Show version info")

    args = parser.parse_args()

    # Handle bare --version
    if args.version:
        cmd_version(args)
        return

    # Handle no command
    if not args.command:
        parser.print_help()
        return

    # Route to command handler
    handlers = {
        "trend": cmd_trend,
        "research": cmd_research,
        "config": cmd_config,
        "sources": cmd_sources,
        "version": cmd_version,
    }

    handler = handlers.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
