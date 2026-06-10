# Contributing to TrendPulse-CLI

First off, thank you for considering contributing to TrendPulse-CLI! It's people like you that make open source great.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue on GitHub with:
- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, etc.)

### Suggesting Features

Feature suggestions are welcome! Please open an issue with:
- A clear description of the proposed feature
- Use cases and benefits
- Any implementation ideas you have

### Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass (`python -m pytest tests/`)
6. Commit with conventional commit messages
7. Push to your branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Adding a New Data Source

To add a new data source:

1. Create a new file in `src/trendpulse/sources/` (e.g., `mysource.py`)
2. Extend the `BaseSource` class
3. Implement the `fetch()` method
4. Register the source in `core/aggregator.py` SOURCE_REGISTRY
5. Add the source to `SourceType` enum in `core/models.py`
6. Add tests in `tests/`
7. Update documentation

### Code Style

- Follow PEP 8
- Use type hints
- Keep functions focused and small
- Add docstrings to public functions and classes
- Maximum line length: 100 characters

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Weibo hot search source
fix: handle rate limiting in Reddit fetcher
docs: update README with new sources
test: add integration tests for GitHub source
refactor: simplify HTML parser
```

## Development Setup

```bash
# Clone the repo
git clone https://github.com/nicepkg/trendpulse-cli.git
cd trendpulse-cli

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/ -v

# Run quickstart
python scripts/quickstart.py
```

## Questions?

Feel free to open an issue for any questions!
