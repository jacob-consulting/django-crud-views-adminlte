"""Experimental navigation (django-crud-views' crud_views_experimental app) under the AdminLTE theme: class keys and
the tree CSS (tracker A23)."""

import re
from pathlib import Path

import lxml.html
import pytest
from crud_views.lib.button_classes import get_button_classes
from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode
from django.contrib.auth import get_user_model
from django.test import RequestFactory
from django.urls import resolve

import crud_views_adminlte
from crud_views_adminlte.buttons import ADMINLTE_BUTTON_CLASSES, theme_button_classes
from tests.crud_views_adminlte.testapp.views import cv_author

PREFIX = "experimental-navigation-"
KEYS = [key for key in ADMINLTE_BUTTON_CLASSES if key.startswith(PREFIX)]
CSS = Path(crud_views_adminlte.__file__).parent / "static" / "crud_views_adminlte" / "crud_views_adminlte.css"
# Every experimental-navigation-* key upstream registers (crud_views_experimental/apps.py): 10 top, 8 tree.
TOP = ["wrapper", "list", "item", "link", "dropdown-link", "link-active", "link-section", "toggle", "group", "dropdown"]
TREE = ["wrapper", "list", "item", "link", "link-active", "link-section", "toggle", "group"]
UPSTREAM_KEYS = {f"{PREFIX}top:{name}" for name in TOP} | {f"{PREFIX}tree:{name}" for name in TREE}


def test_experimental_keys_only_with_the_app():
    without = theme_button_classes(lambda app: False)
    assert not [key for key in without if key.startswith(PREFIX)]
    assert not [key for key in without if key.startswith("workflow:")]
    with_all = theme_button_classes(lambda app: True)
    assert {key for key in with_all if key.startswith(PREFIX)} == UPSTREAM_KEYS


def test_experimental_keys_are_registered():
    assert set(KEYS) == UPSTREAM_KEYS
    registered = get_button_classes()
    for key in KEYS:
        assert registered[key] == ADMINLTE_BUTTON_CLASSES[key], key


@pytest.mark.django_db
def test_tree_renders_with_theme_classes():
    user = get_user_model().objects.create_superuser("admin", "admin@example.com", "admin")
    request = RequestFactory().get("/author/")
    request.user = user
    request.resolver_match = resolve(request.path)
    navigation = Navigation(
        template="crud_views_experimental/navigation/tree.html",
        items=[
            NavNode(id="authors", label="Authors", viewset=cv_author, key="list"),
            NavNode(id="grp", label="Group", children=[NavNode(id="leaf", label="Leaf", url="/leaf/")]),
        ],
    )
    html = navigation.resolve(NavigationContext(request=request)).render()
    doc = lxml.html.fromstring(html)
    assert "cv-adminlte-tree" in doc.get("class").split()
    links = doc.cssselect("a")
    assert links
    for link in links:
        assert "cv-adminlte-tree-row" in link.get("class").split()
    active = [link for link in links if "bg-primary-subtle" in link.get("class").split()]
    assert [link.get("href") for link in active] == ["/author/"]
    assert "cv-adminlte-tree-toggle" in doc.cssselect("[data-cv-experimental-toggle]")[0].get("class").split()


def test_tree_css_styles_theme_classes_only():
    css = CSS.read_text()
    assert ".cv-experimental-navigation-tree " not in css
    selectors = [s.strip() for s in re.findall(r"(?:^|\})\s*([^{}@/][^{}]*)\{", css, re.M)]
    tree = [s for s in selectors if "tree" in s]
    assert tree
    for selector in tree:
        assert ".cv-adminlte-tree" in selector, selector
    # every tree rule carries a tracker comment: on its own line or in the comment right above it
    lines = css.splitlines()
    for number, line in enumerate(lines):
        if "{" in line and ".cv-adminlte-tree" in line.split("{")[0]:
            above = "\n".join(lines[max(0, number - 6) : number])
            assert "tracker A23" in line or (above.rstrip().endswith("*/") and "tracker A23" in above), line
    assert "var(--bs-tertiary-bg)" in css
    assert "--cui-" not in css
