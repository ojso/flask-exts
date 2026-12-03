import pytest

from flask_exts.plugin_core.errors import DuplicatePluginError
from flask_exts.security.registry import Registry


def test_registry_rejects_duplicate_plugin_names():
    registry = Registry()
    first = object()
    registry.register("authorizer", first)

    with pytest.raises(DuplicatePluginError, match="already registered"):
        registry.register("authorizer", object())


def test_replace_overrides_an_existing_plugin():
    registry = Registry()
    registry.register("authorizer", object())
    replacement = object()

    registry.replace("authorizer", replacement)

    assert registry.get("authorizer") is replacement


def test_get_returns_none_for_unknown_names():
    assert Registry().get("missing") is None
