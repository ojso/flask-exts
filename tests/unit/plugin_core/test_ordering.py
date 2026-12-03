import pytest

from flask_exts.plugin_core.ordering import resolve_order


def _deps(mapping):
    """Build a dependencies lookup from a name->deps dict; unknown -> None."""
    return lambda name: mapping.get(name)


def _cycle(path):
    return ValueError("cycle: " + " -> ".join(path))


def _missing(by, dep):
    return KeyError(f"{by} requires {dep}")


def test_empty_names_returns_empty():
    assert resolve_order([], _deps({}), on_cycle=_cycle, on_missing=_missing) == []


def test_independent_names_keep_input_order():
    deps = _deps({"a": [], "b": [], "c": []})
    assert resolve_order(
        ["a", "b", "c"], deps, on_cycle=_cycle, on_missing=_missing
    ) == [
        "a",
        "b",
        "c",
    ]


def test_deep_chain_orders_dependencies_first():
    deps = _deps({"c": ["b"], "b": ["a"], "a": []})
    assert resolve_order(
        ["c", "b", "a"], deps, on_cycle=_cycle, on_missing=_missing
    ) == [
        "a",
        "b",
        "c",
    ]


def test_subset_ordering():
    deps = _deps({"a": [], "b": ["a"], "c": []})
    assert resolve_order(["b", "a"], deps, on_cycle=_cycle, on_missing=_missing) == [
        "a",
        "b",
    ]


def test_cycle_raises_injected_exception_with_path():
    deps = _deps({"a": ["b"], "b": ["a"]})
    with pytest.raises(ValueError, match="cycle: a -> b -> a"):
        resolve_order(["a"], deps, on_cycle=_cycle, on_missing=_missing)


def test_self_dependency_is_cycle():
    deps = _deps({"a": ["a"]})
    with pytest.raises(ValueError, match="cycle: a -> a"):
        resolve_order(["a"], deps, on_cycle=_cycle, on_missing=_missing)


def test_missing_dependency_reports_required_by():
    deps = _deps({"a": ["ghost"]})
    with pytest.raises(KeyError, match="a requires ghost"):
        resolve_order(["a"], deps, on_cycle=_cycle, on_missing=_missing)


def test_missing_top_level_name_reports_none_required_by():
    deps = _deps({})
    with pytest.raises(KeyError, match="None requires ghost"):
        resolve_order(["ghost"], deps, on_cycle=_cycle, on_missing=_missing)


def test_deterministic_across_calls():
    deps = _deps({"a": [], "b": ["a"], "c": []})
    first = resolve_order(["c", "b", "a"], deps, on_cycle=_cycle, on_missing=_missing)
    second = resolve_order(["c", "b", "a"], deps, on_cycle=_cycle, on_missing=_missing)
    assert first == second == ["c", "a", "b"]
