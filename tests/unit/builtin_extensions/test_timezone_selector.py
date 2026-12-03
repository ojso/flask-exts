from flask_exts.builtin_extensions.babel_ext import timezone_selector


def test_timezone_selector_outside_request_context():
    """timezone_selector does not raise outside a request."""
    assert timezone_selector() is None
