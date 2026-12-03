"""Exceptions for the internal plugin kernel.

The package is internal; it is not part of the public Flask-Exts API. Domain
adapters translate these errors to their own public exception types where the
domain already had one.
"""


class PluginError(Exception):
    """Base exception for plugin-kernel failures."""


class DuplicatePluginError(PluginError, ValueError):
    """Raised when a plugin name is already registered."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Plugin '{name}' is already registered.")


class MissingPluginError(PluginError, LookupError):
    """Raised when a plugin name is not registered."""

    def __init__(self, name: str) -> None:
        self.name = name
        super().__init__(f"Plugin '{name}' is not registered.")


class CircularPluginDependencyError(PluginError):
    """Raised when plugin dependencies form a cycle."""

    def __init__(self, path: list[str]) -> None:
        self.path = list(path)
        super().__init__(f"Circular plugin dependency: {' -> '.join(path)}")
