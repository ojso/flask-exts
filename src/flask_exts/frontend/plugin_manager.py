import os

from flask import g
from markupsafe import Markup

from ..plugin_core.discovery import discover_plugin_modules
from ..plugin_core.registry import PluginRegistry
from .plugin_base import PluginBase


class PluginCycleError(Exception):
    pass


class PluginManager:
    def __init__(self):
        self._registry = PluginRegistry(
            on_cycle=lambda path: PluginCycleError(
                f"Circular plugin dependency: {' -> '.join(path)}"
            ),
            on_missing=lambda by, dep: ValueError(f"Plugin '{dep}' is not registered."),
        )
        self._default_plugins = []

    def init_app(self, app):
        plugins_directory = os.path.join(os.path.dirname(__file__), "plugins")
        namespace = f"{__package__}.plugins"
        self.load_from_directory(plugins_directory, namespace, PluginBase)
        self.init_plugins()

    def init_plugins(self):
        for plugin_cls in PluginBase.get_registry().values():
            plugin = plugin_cls()
            self.register_plugin(plugin)

    def register_plugin(self, plugin):
        if plugin.name in self._registry:
            raise ValueError(f"Plugin with name '{plugin.name}' is already registered.")
        self._registry.register(plugin)

    def set_default_plugins(self, names: list[str]):
        for name in names:
            if name not in self._default_plugins and name in self._registry:
                self._default_plugins.append(name)

    def get_request_plugins(self) -> list[str]:
        if not hasattr(g, "_request_plugins"):
            g._request_plugins = []
        return g._request_plugins

    def add_request_plugins(self, names: list[str]) -> None:
        """Add plugins to the current request plugins in flask.g"""
        request_plugins = self.get_request_plugins()
        for name in names:
            if name not in self._default_plugins and name not in request_plugins:
                request_plugins.append(name)

    def ordered_names(self):
        """Returns the names of the active plugins in the order they should be loaded,

        considering their dependencies.
        """
        return self._registry.ordered(
            self._default_plugins + self.get_request_plugins()
        )

    def load_styles(self):
        parts = []
        for name in self.ordered_names():
            part = self._registry.get(name).style()
            if part:
                parts.append(part)
        return Markup("\n".join(parts))

    def load_scripts(self):
        parts = []
        for name in self.ordered_names():
            part = self._registry.get(name).script()
            if part:
                parts.append(part)
        return Markup("\n".join(parts))

    def load_from_directory(self, directory, namespace, base_class=PluginBase):
        """Scans the specified directory for Python files, imports them.

        Args:
            directory: The directory to scan.
            namespace: The namespace of plugins.
            base_class: Kept for backward compatibility; plugin classes
                register themselves through ``PluginBase``.

        Returns:
            None
        """
        discover_plugin_modules(directory, namespace)
