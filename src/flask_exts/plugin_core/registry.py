"""Internal name-keyed plugin registry shared by domain adapters.

The package is internal; it is not part of the public Flask-Exts API. Domain
adapters decide how plugins are constructed, when lifecycle phases run, and how
ordering errors map to their own public exception types.
"""

from collections.abc import Callable, Iterable, Iterator
from typing import Any

from .errors import (
    CircularPluginDependencyError,
    DuplicatePluginError,
    MissingPluginError,
    PluginError,
)
from .ordering import resolve_order

CycleFactory = Callable[[list[str]], Exception]
MissingFactory = Callable[[str | None, str], Exception]


class PluginRegistry:
    """Store plugins by name and order them by declared dependencies.

    Examples:
        registry = PluginRegistry()
        registry.register("cache", cache_plugin)
        registry.register(http_plugin)

        registry.ordered()
        registry.get("cache")
    """

    def __init__(
        self,
        *,
        on_cycle: CycleFactory | None = None,
        on_missing: MissingFactory | None = None,
    ) -> None:
        self._plugins: dict[str, Any] = {}
        self._on_cycle = on_cycle
        self._on_missing = on_missing

    def __contains__(self, name: str) -> bool:
        return name in self._plugins

    def __iter__(self) -> Iterator[str]:
        return iter(self._plugins)

    def __len__(self) -> int:
        return len(self._plugins)

    def register(self, plugin_or_name: Any, instance: Any = None) -> Any:
        """Register a plugin instance.

        Args:
            plugin_or_name: A plugin object with a non-empty ``name`` attribute,
                or the explicit name when ``instance`` is given.
            instance: Plugin instance when the name is passed explicitly.

        Returns:
            The registered plugin instance.

        Raises:
            PluginError: The plugin object has no non-empty name.
            DuplicatePluginError: The name is already registered.
        """
        if instance is None:
            plugin = plugin_or_name
            name = getattr(plugin, "name", None)
            if not name:
                raise PluginError("Plugin instance must define a non-empty name")
        else:
            name = plugin_or_name
            plugin = instance

        if name in self._plugins:
            raise DuplicatePluginError(name)

        self._plugins[name] = plugin
        return plugin

    def replace(self, name: str, plugin: Any) -> Any:
        """Register ``plugin`` under ``name``, replacing an existing entry.

        This is the explicit override path. Normal registration stays
        fail-fast so duplicate wiring errors surface at startup.
        """
        self._plugins[name] = plugin
        return plugin

    def get(self, name: str) -> Any:
        """Return the plugin registered under ``name``, or ``None``."""
        return self._plugins.get(name)

    def require(self, name: str) -> Any:
        """Return the plugin registered under ``name``.

        Raises:
            Exception: The configured missing-plugin exception, or
                ``MissingPluginError`` when no factory was supplied.
        """
        plugin = self.get(name)
        if plugin is None:
            raise self._missing_error(None, name)
        return plugin

    def unregister(self, name: str) -> bool:
        """Remove ``name`` if present.

        Returns:
            bool: ``True`` when an entry was removed.
        """
        return self._plugins.pop(name, None) is not None

    def names(self) -> list[str]:
        """Return registered names in registration order."""
        return list(self._plugins)

    def dependencies_of(self, name: str) -> Iterable[str] | None:
        """Return ``name``'s dependencies, or ``None`` when it is unknown."""
        plugin = self._plugins.get(name)
        if plugin is None:
            return None
        return getattr(plugin, "dependencies", ()) or ()

    def ordered(self, names: Iterable[str] | None = None) -> list[str]:
        """Return names in dependency-respecting order.

        Args:
            names: Optional subset to order. Defaults to every registered name.

        Returns:
            list[str]: Ordered names; independent names keep their input order.

        Raises:
            Exception: The configured cycle/missing exceptions, or the default
                plugin-kernel exceptions when no factories were supplied.
        """
        selected = self.names() if names is None else list(names)
        return resolve_order(
            selected,
            self.dependencies_of,
            on_cycle=self._cycle_error,
            on_missing=self._missing_error,
        )

    def _cycle_error(self, path: list[str]) -> Exception:
        if self._on_cycle is not None:
            return self._on_cycle(path)
        return CircularPluginDependencyError(path)

    def _missing_error(self, required_by: str | None, name: str) -> Exception:
        if self._on_missing is not None:
            return self._on_missing(required_by, name)
        return MissingPluginError(name)
