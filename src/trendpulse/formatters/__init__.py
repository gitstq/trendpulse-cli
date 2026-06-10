#!/usr/bin/env python3
"""
Formatters package initialization.
"""

from .rich_formatter import RichFormatter
from .markdown_formatter import MarkdownFormatter
from .json_formatter import JSONFormatter
from .html_formatter import HTMLFormatter

__all__ = ["RichFormatter", "MarkdownFormatter", "JSONFormatter", "HTMLFormatter"]


def get_formatter(format_name: str):
    """Get formatter by name."""
    formatters = {
        "rich": RichFormatter,
        "markdown": MarkdownFormatter,
        "md": MarkdownFormatter,
        "json": JSONFormatter,
        "html": HTMLFormatter,
    }
    cls = formatters.get(format_name.lower())
    if cls:
        return cls()
    return RichFormatter()
