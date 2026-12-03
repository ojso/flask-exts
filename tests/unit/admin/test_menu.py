from flask_exts.admin.menu import MenuLink


def test_menu_link_returns_its_url():
    """MenuLink.get_url() returns the configured URL."""
    link = MenuLink("Docs", "https://example.com/docs")
    assert link.get_url() == "https://example.com/docs"


def test_menu_link_relative_url():
    link = MenuLink("Home", "/home")
    assert link.get_url() == "/home"
