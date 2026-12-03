"""Regression tests for form field, translation, and uniqueness edge cases."""

from types import SimpleNamespace

import pytest
from wtforms.form import Form
from wtforms.validators import ValidationError

from flask_exts.forms.fields import JSONField
from flask_exts.forms.form.meta import FlaskMeta
from flask_exts.forms.validators.sqla import Unique
from flask_exts.userstore.sqla.models import User


def test_json_field_renders_falsy_values():
    """Falsy JSON values (0, [], {}, False) must round-trip."""

    class F(Form):
        a = JSONField()

    for value, expected in [(0, "0"), ([], "[]"), ({}, "{}"), (False, "false")]:
        form = F(a=value)
        assert form.a._value() == expected

    assert F(a=None).a._value() == ""


def test_get_translations_outside_request_returns_null_translations():
    """get_translations must not return None outside a request."""
    meta = FlaskMeta()
    translations = meta.get_translations(None)
    assert translations is not None
    assert translations.gettext("anything") == "anything"


def test_unique_uses_first_not_scalar_one():
    """Duplicate rows must fail validation instead of raising.

    The fake result only exposes scalars().first(); the old scalar_one_or_none()
    path would raise (AttributeError here, MultipleResultsFound on a real session).
    """

    class FakeResult:
        def scalars(self):
            return self

        def first(self):
            return object()

    class FakeSession:
        def execute(self, stmt):
            return FakeResult()

    validator = Unique(FakeSession(), User, User.username)
    field = SimpleNamespace(data="duplicate")
    form = SimpleNamespace()

    with pytest.raises(ValidationError):
        validator(form, field)


def test_wrap_formdata_ignores_non_dict_json(app):
    """A JSON array must not be treated as a mapping of form fields."""
    with app.test_request_context("/", method="POST", json=[1, 2]):
        assert FlaskMeta().wrap_formdata(None, None) is None
