from flask_exts.datastore.sqla import db
from flask_exts.userstore.sqla.models import User
from flask_exts.userstore.sqla.userstore import SqlaUserStore


def test_save_user_persists_new_user(app):
    """save_user persists a transient user whose id is None."""
    store = SqlaUserStore()
    with app.app_context():
        db.create_all()
        user = User(username="new_user", email="new@example.com")
        assert user.id is None

        store.save_user(user)

        assert user.id is not None
        assert store.get_user_by_username("new_user") is not None
