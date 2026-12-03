from sqlalchemy.orm import Mapped, mapped_column

from flask_exts.datastore.sqla import db


class CallableDefaultModel(db.Model):
    __tablename__ = "callable_default_model"

    id: Mapped[int] = mapped_column(primary_key=True)
    zero_arg: Mapped[str] = mapped_column(default=lambda: "zero")
    context_arg: Mapped[str] = mapped_column(default=lambda ctx: "ctx")


def test_callable_column_defaults_populate_scaffolded_form(
    app, admin, sqla_view_factory
):
    """A callable column default fills the generated create form.

    SQLAlchemy wraps zero-arg callables so they accept a context argument; the
    admin form must show the produced value rather than the callable object.
    """
    with app.app_context():
        db.reset_all()
        view = sqla_view_factory(CallableDefaultModel)
        admin.register_view(view)

        form = view.create_form()

        assert form.zero_arg.data == "zero"
        assert form.context_arg.data == "ctx"
