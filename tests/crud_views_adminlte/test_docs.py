"""The settings block of docs/installation.md must stay the setup the theme's tests run under."""

import re
from pathlib import Path

from django.conf import settings

DOCS = Path(__file__).resolve().parents[2] / "docs" / "installation.md"

# Settings the docs block states in full; the rest of a settings module (database, ...) is the host project's.
SAME_AS_TEST_SETTINGS = [
    "COMPONENTS",
    "TEMPLATES",
    "STATICFILES_FINDERS",
    "SILENCED_SYSTEM_CHECKS",
    "CRISPY_ALLOWED_TEMPLATE_PACKS",
    "CRISPY_TEMPLATE_PACK",
    "CRUD_VIEWS_EXTENDS",
    "CRUD_VIEWS_BREADCRUMB_PREFIX",
    "DJANGO_TABLES2_TEMPLATE",
]


# Apps the main docs block does not list; the optional navigation block adds them.
OPTIONAL_APPS = {"crud_views_experimental"}


def docs_settings() -> dict:
    blocks = re.findall(r"```python\n(.*?)```", DOCS.read_text(), flags=re.DOTALL)
    (block,) = [b for b in blocks if b.startswith("# settings.py\n")]
    namespace: dict = {}
    exec(compile(block, str(DOCS), "exec"), namespace)
    return namespace


def test_docs_settings_snippet():
    snippet = docs_settings()
    for key in SAME_AS_TEST_SETTINGS:
        assert snippet[key] == getattr(settings, key), key

    # The apps the docs list, in the order they matter, are those of the test settings (which add its own test app).
    docs_apps = list(snippet["INSTALLED_APPS"])
    test_apps = [
        app
        for app in settings.INSTALLED_APPS
        if app not in OPTIONAL_APPS and (app in docs_apps or not app.startswith("tests."))
    ]
    assert [app for app in test_apps if app in docs_apps] == [app for app in docs_apps if app in test_apps]
    for app in settings.INSTALLED_APPS:
        if not app.startswith("tests.") and app not in OPTIONAL_APPS:
            assert app in docs_apps, app

    adminlte = snippet["ADMINLTE"]
    for key in ("assets_mode", "sidebar_docs_url", "menu", "filters"):
        assert adminlte[key] == settings.ADMINLTE[key], key


def test_docs_optional_navigation_block():
    blocks = re.findall(r"```python\n(.*?)```", DOCS.read_text(), flags=re.DOTALL)
    (block,) = [b for b in blocks if b.startswith("# settings.py (optional: experimental navigation)")]
    namespace = docs_settings()
    base_apps = list(namespace["INSTALLED_APPS"])
    base_processors = list(namespace["TEMPLATES"][0]["OPTIONS"]["context_processors"])
    exec(compile(block, str(DOCS), "exec"), namespace)

    apps = list(namespace["INSTALLED_APPS"])
    assert apps.index("crud_views_experimental") > apps.index("crud_views.apps.CrudViewsConfig")
    assert len(apps) == len(base_apps) + 1
    assert namespace["CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION"]
    processors = list(namespace["TEMPLATES"][0]["OPTIONS"]["context_processors"])
    assert processors == [*base_processors, "crud_views_adminlte.context_processors.sidebar_navigation"]
    assert processors.index("crud_views_adminlte.context_processors.sidebar_navigation") > processors.index(
        "django_adminlte4.context_processors.adminlte"
    )
