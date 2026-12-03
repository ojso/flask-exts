"""Internal shared plugin kernel.

This package is not part of Flask-Exts' public API. Domain packages adapt it to
their own registration, lifecycle, and error contracts.
"""

from .base import Plugin
from .discovery import discover_plugin_modules
from .errors import (
    CircularPluginDependencyError,
    DuplicatePluginError,
    MissingPluginError,
    PluginError,
)
from .ordering import resolve_order
from .registry import PluginRegistry

__all__ = [
    "CircularPluginDependencyError",
    "DuplicatePluginError",
    "MissingPluginError",
    "Plugin",
    "PluginError",
    "PluginRegistry",
    "discover_plugin_modules",
    "resolve_order",
]
