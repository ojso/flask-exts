"""Shared dependency-ordering kernel for plugin registries.

This module holds the single topological-sort implementation used by the
extension, frontend, and security registries. It is a pure function: it owns
no registry state and binds no subsystem's exception types. Callers inject the
cycle/missing exceptions so each keeps its public contract.

The package is internal; it is not part of the public Flask-Exts API.
"""

from collections.abc import Callable, Iterable


def resolve_order(
    names: Iterable[str],
    dependencies: Callable[[str], Iterable[str] | None],
    *,
    on_cycle: Callable[[list[str]], Exception],
    on_missing: Callable[[str | None, str], Exception],
) -> list[str]:
    """Return ``names`` in dependency-respecting (topological) order.

    Independent names keep their input order, so the result is deterministic.

    Args:
        names: Names to order; may be the full set or a subset.
        dependencies: Returns the dependency names of a name, or ``None`` when
            the name is unknown.
        on_cycle: Called with the cycle path (e.g. ``["a", "b", "a"]``); returns
            the exception to raise.
        on_missing: Called with ``(required_by, missing_name)``; returns the
            exception to raise. ``required_by`` is ``None`` for a top-level name.

    Returns:
        list[str]: Topologically ordered names.

    Raises:
        Exception: Whatever ``on_cycle`` / ``on_missing`` return.
    """
    order: list[str] = []
    done: set[str] = set()
    in_progress: list[str] = []

    def visit(name: str, required_by: str | None) -> None:
        if name in done:
            return
        if name in in_progress:
            path = in_progress[in_progress.index(name) :] + [name]
            raise on_cycle(path)
        deps = dependencies(name)
        if deps is None:
            raise on_missing(required_by, name)
        in_progress.append(name)
        for dep in deps:
            visit(dep, name)
        in_progress.pop()
        done.add(name)
        order.append(name)

    for name in names:
        visit(name, None)
    return order
