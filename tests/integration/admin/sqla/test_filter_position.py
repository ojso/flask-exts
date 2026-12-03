from flask_exts.datastore.sqla import db

from .models.admin_records import AdminTestModel


def test_invalid_filter_position_is_ignored(
    app, admin, sqla_view_factory, login_as_admin
):
    """A non-numeric filter position must not crash the list view."""
    with app.app_context():
        db.reset_all()
        view = sqla_view_factory(AdminTestModel, column_filters=["name"])
        admin.register_view(view)
        login_as_admin()

        with app.test_request_context("/?fltx_0=1"):
            active = view.get_active_filters()

        assert not active
