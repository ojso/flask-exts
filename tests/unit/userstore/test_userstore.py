import pytest

from flask_exts.userstore.sqla.userstore import SqlaUserStore


def test_remove_user_raises_not_implemented():
    """remove_user raises NotImplementedError instead of returning it."""
    store = SqlaUserStore()
    with pytest.raises(NotImplementedError):
        store.remove_user(1)
