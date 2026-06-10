<p align="center">
  <img src="docs/logo.jpg" alt="TrendPulse-CLI Logo" width="120" height="120">
</p>

<h1 align="center">TrendPulse-CLI</h1>

<p align="center">
  <strong>Lightweight Terminal Multi-Source Trend Aggregation & Intelligent Research Engine</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/trendpulse-cli/releases"><img src="https://img.shields.io/github/v/release/gitstq/trendpulse-cli?style=flat-square" alt="Release"></a>
  <a href="https://github.com/gitstq/trendpulse-cli/blob/main/LICENSE"><img src="https://img.shields.io/github/license/gitstq/trendpulse-cli?style=flat-square" alt="License"></a>
  <a href="https://github.com/gitstq/trendpulse-cli/stargazers"><img src="https://img.shields.io/github/stars/gitstq/trendpulse-cli?style=flat-square" alt="Stars"></a>
  <img src="https://img.shields.io/badge/Python-3.9+-blue?style=flat-square" alt="Python">
  <img src="https://img.shields.io/badge/Zero_API_Keys-9_Sources-green?style=flat-square" alt="Zero API Keys">
</p>

<p align="center">
  <a href="README.md">English</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.zh-TW.md">繁體中文</a>
</p>

---

## Introduction

TrendPulse-CLI is a lightweight, standalone terminal tool that aggregates trending content from **9 major platforms** — GitHub Trending, Hacker News, Reddit, Product Hunt, Zhihu, Weibo, Bilibili, TechCrunch, and DEV.to — into a single, unified research report.

**Zero API keys required.** Just install and run.

Inspired by the need for a unified trend research tool that bridges both English and Chinese tech communities, TrendPulse-CLI provides instant access to what's trending across the global developer ecosystem.

## Features

- **9 Data Sources** — GitHub Trending, Hacker News, Reddit, Product Hunt, Zhihu (知乎), Weibo (微博), Bilibili (B站), TechCrunch, DEV.to
- **Zero API Keys** — Core sources work out of the box, no configuration needed
- **Chinese Platform Support** — Native integration with Zhihu, Weibo, and Bilibili
- **Multi-Format Output** — Rich terminal, Markdown, JSON, self-contained HTML (dark mode)
- **Local LLM Summarization** — Optional Ollama integration for AI-powered summaries
- **HTTP Caching** — Smart caching with configurable TTL to reduce API calls
- **Proxy Support** — Built-in proxy configuration for restricted networks
- **Concurrent Fetching** — Multi-threaded source fetching for fast results
- **Deduplication** — Automatic URL-based deduplication across sources
- **Lightweight** — Only 2 dependencies: `requests` and `beautifulsoup4`

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/trendpulse-cli.git
cd trendpulse-cli

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install .
```

### Basic Usage

```bash
# View all trending items
trendpulse trend

# Trend from specific sources
trendpulse trend --sources github hn reddit

# Deep research on a topic
trendpulse research "AI tools"

# Research with AI summary (requires Ollama)
trendpulse research "large language models" --summarize

# Save report as HTML
trendpulse research "Rust programming" --format html --output report.html

# Save report as Markdown
trendpulse research "WebAssembly" --format markdown --output report.md

# Save report as JSON
trendpulse research "edge computing" --format json --output report.json
```

### Available Commands

| Command | Description |
|---------|-------------|
| `trendpulse trend` | Fetch and display trending items |
| `trendpulse research <query>` | Deep research on a topic |
| `trendpulse sources` | List available data sources |
| `trendpulse config --show` | Show current configuration |
| `trendpulse config --format markdown` | Set default output format |
| `trendpulse config --language zh-CN` | Set output language |
| `trendpulse config --proxy http://127.0.0.1:7890` | Set HTTP proxy |
| `trendpulse config --model qwen2` | Enable Ollama with specific model |

## Data Sources

| Source | Type | API Key Required | Description |
|--------|------|:---:|-------------|
| GitHub Trending | English | No | Trending repositories by language/time |
| Hacker News | English | No | Top/new/best stories from HN |
| Reddit | English | No | Popular posts from tech subreddits |
| Product Hunt | English | No | Trending new products |
| Zhihu (知乎) | Chinese | No | Hot topics from Zhihu Hot List |
| Weibo (微博) | Chinese | No | Hot search trends from Weibo |
| Bilibili (B站) | Chinese | No | Popular videos from Bilibili |
| TechCrunch | English | No | Latest tech industry news |
| DEV.to | English | No | Trending developer articles |

## Configuration

Configuration is stored at `~/.config/trendpulse/config.json`.

```bash
# Show current configuration
trendpulse config --show

# Set output format
trendpulse config --format html

# Set language
trendpulse config --language zh-CN

# Enable/disable sources
trendpulse config --enable github hackernews zhihu
trendpulse config --disable reddit producthunt

# Set proxy (for users in restricted networks)
trendpulse config --proxy http://127.0.0.1:7890

# Enable Ollama summarization
trendpulse config --model llama3
trendpulse config --ollama-url http://localhost:11434

# Reset to defaults
trendpulse config --reset
```

## Ollama Integration

For AI-powered summarization, install [Ollama](https://ollama.ai) and run a supported model:

```bash
# Install and run a model
ollama pull llama3
ollama serve

# Use in TrendPulse
trendpulse research "AI agents" --summarize --model llama3
```

## Design Philosophy

- **Zero Friction** — Works immediately after installation, no API keys needed
- **Bilingual** — Bridges English and Chinese tech communities
- **Extensible** — Easy to add new data sources via the plugin-like architecture
- **Privacy First** — All processing happens locally; optional Ollama runs on your machine
- **Offline Friendly** — Cached results available even without network

## Project Structure

```
trendpulse-cli/
├── src/trendpulse/
│   ├── __init__.py          # Package init & exports
│   ├── cli.py               # CLI entry point & argument parsing
│   ├── core/
│   │   ├── models.py        # Data models (TrendItem, ResearchReport)
│   │   ├── config.py         # Configuration management
│   │   ├── client.py         # HTTP client with caching
│   │   ├── aggregator.py     # Multi-source aggregation engine
│   │   └── ollama.py         # Local LLM integration
│   ├── sources/
│   │   ├── base.py           # Abstract base source class
│   │   ├── github.py         # GitHub Trending fetcher
│   │   ├── hackernews.py     # Hacker News fetcher
│   │   ├── reddit.py         # Reddit fetcher
│   │   ├── producthunt.py    # Product Hunt fetcher
│   │   ├── zhihu.py          # Zhihu (知乎) fetcher
│   │   ├── weibo.py          # Weibo (微博) fetcher
│   │   ├── bilibili.py       # Bilibili (B站) fetcher
│   │   ├── techcrunch.py     # TechCrunch fetcher
│   │   └── devto.py          # DEV.to fetcher
│   └── formatters/
│       ├── rich_formatter.py  # Terminal output
│       ├── markdown_formatter.py  # Markdown output
│       ├── json_formatter.py  # JSON output
│       └── html_formatter.py  # HTML report output
├── tests/                    # Unit tests
├── scripts/                  # Utility scripts
├── docs/                     # Documentation & logo
├── pyproject.toml            # Project metadata
├── requirements.txt          # Dependencies
└── LICENSE                   # MIT License
```

## Development

```bash
# Clone and setup
git clone https://github.com/gitstq/trendpulse-cli.git
cd trendpulse-cli
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/ -v

# Run quickstart verification
python scripts/quickstart.py

# Development mode
PYTHONPATH=src python -m trendpulse.cli trend
```

## Roadmap

- [ ] More Chinese platforms (Xiaohongshu, Douyin, WeChat Official Accounts)
- [ ] Korean/Japanese platform support
- [ ] SQLite-based trend history and comparison
- [ ] Watchlist & scheduled monitoring
- [ ] Interactive TUI mode
- [ ] Export to Notion/Obsidian
- [ ] Docker container deployment
- [ ] Web dashboard interface

## Contributing

Contributions are welcome! Please read the [Contributing Guide](CONTRIBUTING.md) for details.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  <sub>Built with Python. Powered by open data.</sub>
</p>
