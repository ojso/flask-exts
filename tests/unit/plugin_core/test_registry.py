import pytest

from flask_exts.plugin_core.errors import (
    CircularPluginDependencyError,
    DuplicatePluginError,
    MissingPluginError,
    PluginError,
)
from flask_exts.plugin_core.registry import PluginRegistry


class FakePlugin:
    def __init__(self, name, dependencies=()):
        self.name = name
        self.dependencies = list(dependencies)


def test_register_uses_the_plugin_name():
    registry = PluginRegistry()
    plugin = FakePlugin("a")

    assert registry.register(plugin) is plugin
    assert registry.get("a") is plugin
    assert "a" in registry
    assert len(registry) == 1
    assert registry.names() == ["a"]


def test_register_accepts_an_explicit_name():
    registry = PluginRegistry()
    plugin = object()

    registry.register("service", plugin)

    assert registry.get("service") is plugin
    assert registry.dependencies_of("service") == ()


def test_register_rejects_a_plugin_without_a_name():
    class Nameless:
        pass

    with pytest.raises(PluginError, match="non-empty name"):
        PluginRegistry().register(Nameless())


def test_duplicate_registration_fails_fast():
    registry = PluginRegistry()
    first = object()
    registry.register("a", first)

    with pytest.raises(DuplicatePluginError, match="already registered") as excinfo:
        registry.register("a", object())

    assert isinstance(excinfo.value, ValueError)
    assert registry.get("a") is first


def test_replace_is_the_explicit_override_path():
    registry = PluginRegistry()
    registry.register("a", object())
    replacement = object()

    assert registry.replace("a", replacement) is replacement
    assert registry.get("a") is replacement


def test_unregister_removes_only_known_names():
    registry = PluginRegistry()
    registry.register("a", object())

    assert registry.unregister("a") is True
    assert registry.unregister("a") is False
    assert registry.get("a") is None


def test_require_returns_registered_plugins_and_raises_for_missing():
    registry = PluginRegistry()
    plugin = object()
    registry.register("a", plugin)

    assert registry.require("a") is plugin
    with pytest.raises(MissingPluginError, match="'ghost' is not registered"):
        registry.require("ghost")


def test_ordered_sorts_dependencies_before_dependents():
    registry = PluginRegistry()
    registry.register(FakePlugin("c", ["b"]))
    registry.register(FakePlugin("b", ["a"]))
    registry.register(FakePlugin("a"))

    assert registry.ordered() == ["a", "b", "c"]


def test_ordered_keeps_independent_registration_order():
    registry = PluginRegistry()
    registry.register(FakePlugin("a"))
    registry.register(FakePlugin("b"))
    registry.register(FakePlugin("c"))

    assert registry.ordered() == ["a", "b", "c"]


def test_ordered_supports_a_subset():
    registry = PluginRegistry()
    registry.register(FakePlugin("a"))
    registry.register(FakePlugin("b", ["a"]))
    registry.register(FakePlugin("c"))

    assert registry.ordered(["b", "a"]) == ["a", "b"]


def test_ordered_uses_injected_exception_factories():
    registry = PluginRegistry(
        on_cycle=lambda path: LookupError("cycle " + " -> ".join(path)),
        on_missing=lambda by, dep: KeyError(f"{by} requires {dep}"),
    )
    registry.register(FakePlugin("a", ["b"]))
    registry.register(FakePlugin("b", ["a"]))

    with pytest.raises(LookupError, match="cycle a -> b -> a"):
        registry.ordered()


def test_ordered_default_cycle_error_contains_the_path():
    registry = PluginRegistry()
    registry.register(FakePlugin("a", ["b"]))
    registry.register(FakePlugin("b", ["a"]))

    with pytest.raises(CircularPluginDependencyError, match="a -> b -> a"):
        registry.ordered()


def test_ordered_default_missing_error_names_the_dependency():
    registry = PluginRegistry()
    registry.register(FakePlugin("a", ["ghost"]))

    with pytest.raises(MissingPluginError, match="'ghost' is not registered"):
        registry.ordered()


def test_dependencies_of_returns_none_for_unknown_names():
    assert PluginRegistry().dependencies_of("ghost") is None
