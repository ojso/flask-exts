"""Object-level authorization must reject inactive accounts.

``RBACAuthorizer.allow`` denies inactive users; ``authorize_object`` must apply
the same ``is_active`` gate when the method is called directly.
"""

from typing import ClassVar

from flask_exts.security.authorizer.rbac_authorizer import RBACAuthorizer, Role


class _User:
    def __init__(self, is_active):
        self.is_active = is_active
        self.is_authenticated = True
        self.id = 7

    def get_roles(self):
        return ["editor"]

    def get_permissions(self):
        return []


class _App:
    config: ClassVar[dict] = {}


def _view():
    return type("View", (), {})()


def _fn():
    pass


def test_authorize_object_denies_inactive_user():
    authorizer = RBACAuthorizer()
    authorizer.init_app(_App())
    requirement = Role("editor")

    active = _User(is_active=True)
    inactive = _User(is_active=False)

    assert authorizer.authorize_object(_view(), _fn, object(), requirement, user=active)
    assert (
        authorizer.authorize_object(_view(), _fn, object(), requirement, user=inactive)
        is False
    )
