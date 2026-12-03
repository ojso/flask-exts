import sys

from flask_exts.plugin_core.discovery import discover_plugin_modules


def test_discover_imports_only_matching_modules(tmp_path, monkeypatch):
    package = tmp_path / "discovery_fixture_pkg"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "alpha_plugin.py").write_text("VALUE = 1\n", encoding="utf-8")
    (package / "beta_plugin.py").write_text("VALUE = 2\n", encoding="utf-8")
    (package / "plugin.py").write_text("VALUE = 0\n", encoding="utf-8")
    (package / "notes.txt").write_text("ignore\n", encoding="utf-8")

    monkeypatch.syspath_prepend(str(tmp_path))

    imported = discover_plugin_modules(str(package), "discovery_fixture_pkg")

    assert imported == ["alpha_plugin", "beta_plugin"]
    assert "discovery_fixture_pkg.alpha_plugin" in sys.modules
    assert "discovery_fixture_pkg.beta_plugin" in sys.modules
    assert "discovery_fixture_pkg.plugin" not in sys.modules
