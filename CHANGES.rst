Changelog
=========

All notable changes to this project are documented in this file.

1.0.1 - 2026-12-03
------------------

Fixed
~~~~~

- External menu links keep their configured URL; the navbar no longer renders
  ``href="None"`` for link items.

- Numeric "in list" filters coerce and validate their input, so non-numeric
  values are rejected instead of reaching the database as strings.

- ``FileSize`` measures the uploaded stream instead of trusting the
  client-provided ``Content-Length``, so a forged header cannot bypass the
  limit.

- ``SmtpSSL`` sends a caller-supplied ``From`` header and delivers ``Bcc``
  recipients without leaving the ``Bcc`` header in the message.

- ``JSONField`` round-trips falsy values (``0``, ``false``, ``[]``, ``{}``)
  instead of rendering them as an empty string.

- ``Unique`` validates against the first matching row, so pre-existing
  duplicates produce a validation error instead of a server error.

- Form data extraction ignores JSON bodies that are not objects, and
  translation lookup works outside a request context.

- The admin list view ignores malformed filter positions instead of raising.

- ``save_user`` persists a new user whose ``id`` is still ``None``.

- Object-level authorization denies inactive users, matching the view-level
  authorization gate.

- ``timezone_selector`` returns ``None`` outside a request instead of raising.

Changed
~~~~~~~

- Extension, frontend-plugin, and security-plugin registration now share an
  internal registry. Registering a security plugin under an existing name now
  raises ``ValueError`` instead of silently replacing the existing instance;
  use the registry's explicit replace path when an override is intended.

- ``remove_user`` raises ``NotImplementedError`` instead of returning the
  exception class, so callers no longer treat the unsupported operation as
  success.

1.0.0 - 2026-11-25
------------------

Added
~~~~~

- The admin navbar renders a language selector when
  ``BABEL_ACCEPT_LANGUAGES`` lists at least two locales. Each entry keeps the
  current URL and sets ``lang``, and language names come from Babel. The current
  language is shown with the built-in globe icon.

Changed
~~~~~~~

- Object-level authorization now rejects views that enable ``can_delete``
  without a ``delete_view`` object requirement or an explicit
  ``object_requirement_exempt`` entry. Previously the view only emitted a
  warning even though the delete entry skipped the object check.

- The default portal landing page now shows installation and quick-start
  guidance instead of language shortcut links.

Fixed
~~~~~

- Rescanning admin views skips a view name already present on the ``Admin``
  instance, so a view registered directly on the admin is not registered a
  second time and no duplicate-view error is raised.

0.6.0 - 2026-11-25
------------------

Added
~~~~~

- Object-level authorization can be declared per exposed view method with
  ``object_requirements``. The admin view wrapper resolves the records a
  request touches and evaluates the requirement before the handler runs, with
  startup validation for inline models, editable list columns, and bulk
  actions. Views that already declare ``Predicate`` requirements must add the
  matching ``object_requirements`` entries (or ``object_requirement_exempt``)
  for the capabilities they enable.

Fixed
~~~~~

- ``form_excluded_columns`` now removes fields from generated create and edit
  forms even when ``form_columns`` or ``create_form_columns`` is set, and when
  the field list is inferred from the model. Previously the exclusion was only
  applied when no field list was provided.

- ``ajax_refs`` configured on an ``InlineForm`` now create AJAX loaders for
  child relationship fields instead of raising ``TypeError``. The generated
  child form renders those fields as AJAX-backed selects and persists the
  selected related record.

- Extensions registered after application startup now notify already
  initialized extensions through ``on_extension_registered``. The admin
  extension uses that hook to pick up views from late registered
  ``AdminViewMixin`` providers without a manual refresh.

0.5.0 - 2026-11-18
------------------

Added
~~~~~

- ``RBACAuthorizer`` adds an optional Flask-RPBAC style authorization model:
  ``Role``, ``Permission`` and ``Predicate`` requirements can be composed with
  ``All`` / ``Any`` / ``Not`` and declared on views through ``permission``,
  ``permissions`` and ``roles``. An authenticated, active ``admin`` passes the
  shared view gate before any requirement runs. Select it with
  ``SECURITY_AUTHORIZER = "rbac"``; the default remains ``SimpleAuthorizer``.
  See :doc:`advanced/authorization`.
- ``View.login_required_functions`` declares exposed methods that require an
  authenticated user on views with ``allow_access = True``. Anonymous calls to
  a listed method are denied with the view's forbidden response (403 by
  default); unlisted methods stay public. Views with ``allow_access = False``
  now require an authenticated user for every method. Unknown method names fail
  when the view is constructed.

Changed
~~~~~~~

- Model timestamps and login-lockout timestamps are timezone-aware UTC.
  Databases without timezone support store the UTC wall time; existing rows
  are interpreted as UTC.
- CSV and tablib exports continue to write values as-is. Spreadsheet
  formula-injection neutralization is intentionally not applied.
- The ``admin`` role is the only built-in superuser. An authenticated, active
  ``admin`` passes every view through the shared gate before role or permission
  requirements run.

Fixed
~~~~~

- ``FileSize`` validates using ``Content-Length`` or a seek-to-end lookup
  instead of reading the whole upload into memory.
- Negative ``page`` and ajax ``offset`` values are clamped to zero.
- Pagination links preserve the zero-based page number, so the second page and
  later pages open the requested page.
- The default admin view is the first exposed ``/`` or ``/index/`` method
  instead of the last one returned by ``inspect.getmembers``.
- ``User.get_or_create_totp_secret`` flushes instead of committing.
- Boolean admin formatters escape the generated title attribute.
- ``Security.init_app`` explains that ``SECRET_KEY`` must be configured first.
- Token serializers without an explicit default use 30 minutes instead of 7
  days.

Removed
~~~~~~~

- **Breaking:** ``flask_exts.admin.login_required`` is removed. Declare the
  method name in ``View.login_required_functions`` instead; anonymous requests
  now receive the view's 403 response rather than a login redirect.
- Remove the unused ``flask_exts.usercenter.auth_requires`` module.

Security
~~~~~~~~

- CSRF session tokens use ``secrets.token_urlsafe`` instead of SHA-1.
- JWT decoding requires the ``iat`` claim.

0.4.3 - 2026-11-15
------------------

This version was prepared but never published; its changes first shipped in
0.5.0.

Added
~~~~~

- Add ``jwt_encode_for_user`` and ``password_fingerprint`` helpers, plus the
  ``JWT_LEEWAY`` configuration.
- Add safe response-header defaults and ``SECURITY_REQUIRE_HTTPS``, governed by
  the ``SECURITY_*`` settings.
- Add ``SECURITY_COOKIE_DEFAULTS_ENABLED`` to opt out of the Cookie defaults;
  invalid ``SECURITY_HEADERS`` or ``SECURITY_HSTS`` values now fail at
  startup instead of on every response.

Changed
~~~~~~~

- **Breaking:** JWT handling is hardened: ``HS256``/``HS384``/``HS512`` only,
  a dedicated ``JWT_SECRET_KEY`` of at least 32 bytes, an ``iat`` claim,
  strict ``id``/``amr`` parsing, and case-insensitive ``Bearer``.
- **Breaking:** ``load_user_from_request`` requires a ``pwd`` fingerprint and
  rejects older tokens; TFA-enabled users must also present ``amr`` with
  ``otp``.
- ``SESSION_COOKIE_SAMESITE`` and ``REMEMBER_COOKIE_SAMESITE`` default to
  ``Lax``; both and the response headers can be overridden.

Security
~~~~~~~~

- Bind tokens to the current password hash, require second-factor
  authentication, and apply secure Cookie/header defaults.

0.4.2 - 2026-11-13
------------------

Added
~~~~~

- Add failed-login lockout to ``SqlaUserStore``: ``users`` gains
  ``failed_login_count`` and ``locked_until``, password and second-factor
  failures share the counter, and the delay doubles up to a configurable cap.
- Add the login contract to ``UserStore``
  (``login_user_by_username_password``, ``is_locked``,
  ``record_login_failure``, ``clear_login_failures``) so custom stores can
  provide the same lockout behavior.

0.4.1 - 2026-11-11
------------------

Changed
~~~~~~~

- Use uv for development setup and dependency management; installing
  development dependencies with pip is deprecated.
- Require WTForms 3.3.2 or later.

Fixed
~~~~~

- Format ``time`` and ``datetime`` values in admin views as ``HH:MM:SS`` and
  ``YYYY-MM-DD HH:MM:SS``.
- Avoid WTForms 3.3 deprecation warnings and support string, dict,
  callable, and three-item tuple ``choices`` in ``ChoiceField``, while
  preserving ``render_kw`` and ``optgroup`` when rendering.

0.4.0 - 2026-11-04
------------------

Added
~~~~~

- Add inline-model support to views.

Fixed
~~~~~

- Show the decrypted TOTP secret during authenticator setup.

0.3.1 - 2026-10-11
------------------

Added
~~~~~

- Add reusable modal form flows and improve two-factor authentication setup.

Changed
~~~~~~~

- Improve SQLAlchemy lifecycle management, session configuration, and in-memory
  SQLite support.
- Allow extensions to provide admin views for automatic registration, and
  clarify duplicate extension-name errors.

0.3.0 - 2026-10-07
------------------

Added
~~~~~

- Add user registration, login, logout, profile management, and user-center
  views.
- Add email verification, email change, password reset, and recovery
  workflows.
- Add a SQLAlchemy-backed user store with user profiles and role management.
- Add authentication and role-based authorization.
- Add TOTP-based two-factor authentication and recovery codes.

0.2.0 - 2026-01-07
------------------

Added
~~~~~

- Add an extension system with registration, dependency management, and
  lifecycle hooks.
- Add an admin interface with model views, CRUD operations, filtering, sorting,
  pagination, and data export.
- Add SQLAlchemy integration for database access, model forms, relationships,
  and queries.
- Add form fields, widgets, validators, and CSRF protection.
- Add email delivery and notification support.
- Add frontend plugin management and Bootstrap-based components.
- Add Babel integration for localization.

0.1.0 - 2024-03-20
------------------

Added
~~~~~

- Initial release of the Flask-Exts package and documentation.
