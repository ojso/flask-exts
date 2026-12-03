"""Minimal plugin identity shared by the internal plugin kernel.

The package is internal; it is not part of the public Flask-Exts API. Domain
packages adapt this base to their own registration and lifecycle contracts.
"""

from collections.abc import Iterable


class Plugin:
    """Base class for plugin-like objects.

    ``name`` identifies the plugin inside a registry. ``dependencies`` lists
    names that must be ordered before it. Lifecycle methods are optional
    no-ops so domains that need them can override them without forcing the
    others to implement anything.
    """

    name: str = ""
    dependencies: Iterable[str] = ()

    def init_app(self, app) -> None:
        """Build this plugin's own services for ``app``."""

    def post_init(self, app) -> None:
        """Wire into other plugins after every ``init_app`` has run."""

    def shutdown(self) -> None:
        """Release resources."""
