"""Import plugin modules from a directory.

The frontend plugin manager used to own this logic. It stays generic so other
domains can opt into directory discovery without copying the import dance.

The package is internal; it is not part of the public Flask-Exts API.
"""

import importlib
import os


def discover_plugin_modules(
    directory: str,
    namespace: str,
    *,
    suffix: str = "plugin.py",
) -> list[str]:
    """Import every matching module in ``directory``.

    Args:
        directory: Filesystem directory to scan.
        namespace: Import package containing the modules.
        suffix: Only files ending with this suffix are imported; files starting
            with ``__`` and the bare suffix are skipped.

    Returns:
        list[str]: Imported module names, sorted for deterministic discovery.
    """
    imported: list[str] = []
    for filename in sorted(os.listdir(directory)):
        if not filename.endswith(suffix):
            continue
        if filename == suffix or filename.startswith("__"):
            continue
        module_name = filename[:-3]
        importlib.import_module(f"{namespace}.{module_name}")
        imported.append(module_name)
    return imported
