"""Experimental navigation (django-crud-views' crud_views_experimental app) under the AdminLTE theme: class keys, the
tree CSS (tracker A23) and the sidebar bridge (tracker A21, A22)."""

import copy
import re
from pathlib import Path
from unittest import mock

import lxml.html
import pytest
from crud_views.lib.button_classes import get_button_classes
from crud_views_experimental.navigation import Navigation, NavigationContext, NavNode, ResolvedNode
from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import resolve, reverse

import crud_views_adminlte
from crud_views_adminlte.buttons import ADMINLTE_BUTTON_CLASSES, theme_button_classes
from crud_views_adminlte.context_processors import sidebar_items, sidebar_navigation
from tests.crud_views_adminlte.testapp.models import Author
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


# --------------------------------------------------------------------------- sidebar bridge (tracker A21, A22)

PROCESSOR = "crud_views_adminlte.context_processors.sidebar_navigation"
NAVS = {
    name: f"tests.crud_views_adminlte.testapp.navigation.{name}"
    for name in ("main", "prefix", "escaped", "icons", "owned")
}


def templates_with_processor():
    """The test settings' TEMPLATES with the theme's processor after the host's (the global settings leave it out)."""
    templates = copy.deepcopy(settings.TEMPLATES)
    processors = templates[0]["OPTIONS"]["context_processors"]
    assert processors[-1] == "django_adminlte4.context_processors.adminlte"
    processors.append(PROCESSOR)
    return templates


def bridge(navigation="main"):
    return override_settings(
        TEMPLATES=templates_with_processor(), CRUD_VIEWS_NAVS=NAVS, CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION=navigation
    )


def menu(response):
    assert response.status_code == 200
    (element,) = lxml.html.fromstring(response.content.decode()).cssselect(".sidebar-menu")
    return element


def hrefs(element):
    return [a.get("href") for a in element.cssselect("a.nav-link") if a.get("href") != "#"]


def active_hrefs(element):
    return [a.get("href") for a in element.cssselect("a.nav-link") if "active" in a.classes and a.get("href") != "#"]


class SidebarBridgeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser("admin", "admin@example.com", "admin")
        cls.author = Author.objects.create(name="Ursula Le Guin")

    def make_user(self, *codenames):
        user = get_user_model().objects.create_user("-".join(codenames) or "nobody", password="demo")
        user.user_permissions.set(Permission.objects.filter(codename__in=codenames))
        return user

    def get(self, path, user=None):
        if user is not None:
            self.client.force_login(user)
        return self.client.get(path)

    def test_processor_is_a_noop_without_setting(self):
        """Review Focus 2: the host's ADMINLTE["menu"] sidebar, with and without the processor listed."""
        host = hrefs(menu(self.get(reverse("author-list"), self.admin)))
        assert host == [reverse("dashboard:index"), reverse("author-list")]
        with override_settings(TEMPLATES=templates_with_processor(), CRUD_VIEWS_NAVS=NAVS):
            assert hrefs(menu(self.get(reverse("author-list")))) == host
        request = RequestFactory().get("/")
        with override_settings(CRUD_VIEWS_NAVS=NAVS):
            assert sidebar_navigation(request) == {}

    def test_request_without_user_gets_empty_sidebar(self):
        request = RequestFactory().get("/")
        assert not hasattr(request, "user")
        with override_settings(CRUD_VIEWS_NAVS=NAVS, CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION="main"):
            assert list(sidebar_navigation(request)["adminlte_menu_sidebar"]) == []

    def test_topnav_entry_still_renders_in_the_top_bar(self):
        """The bridge replaces the sidebar only: an ADMINLTE["menu"] entry flagged topnav stays in the top bar."""
        adminlte = {
            **settings.ADMINLTE,
            "menu": [*settings.ADMINLTE["menu"], {"text": "Handbook", "url": "/handbook/", "topnav": True}],
        }
        with bridge(), override_settings(ADMINLTE=adminlte):
            response = self.get(reverse("shell"), self.admin)
            bar = lxml.html.fromstring(response.content.decode()).cssselect("nav.app-header")
        assert [a.get("href") for a in bar[0].cssselect("a") if a.text_content().strip() == "Handbook"] == [
            "/handbook/"
        ]
        assert "/handbook/" not in hrefs(menu(response))

    def test_processor_is_lazy(self):
        """The navigation is resolved when the value is first used, not when the processor runs."""
        request = RequestFactory().get("/")
        request.user = self.admin
        with (
            override_settings(CRUD_VIEWS_NAVS=NAVS, CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION="main"),
            mock.patch("crud_views_experimental.navigation.resolve_navigation") as resolve,
        ):
            value = sidebar_navigation(request)["adminlte_menu_sidebar"]
            resolve.assert_not_called()
            resolve.return_value = mock.Mock(nodes=[])
            assert list(value) == []
            resolve.assert_called_once()

    def test_group_becomes_header_and_links_follow(self):
        with bridge():
            element = menu(self.get(reverse("shell"), self.admin))
        items = element.xpath("./li")
        assert [li.text_content().split() for li in items] == [
            ["Library"],
            ["Authors"],
            ["More", "New", "author"],
            ["Card", "authors"],
        ]
        assert "nav-header" in items[0].classes
        assert hrefs(element) == [reverse("author-list"), reverse("author-create"), reverse("card_author-card")]

    def test_nested_group_becomes_treeview(self):
        with bridge():
            element = menu(self.get(reverse("shell"), self.admin))
        (treeview,) = element.cssselect("li > ul.nav-treeview")
        (parent,) = treeview.getparent().cssselect(":scope > a.nav-link")
        assert parent.get("href") == "#"
        assert "More" in parent.text_content()
        assert parent.cssselect("i.nav-icon.bi.bi-three-dots")
        assert hrefs(treeview) == [reverse("author-create")]

    def test_current_page_link_is_active(self):
        with bridge():
            element = menu(self.get(reverse("card_author-card"), self.admin))
        assert active_hrefs(element) == [reverse("card_author-card")]
        with bridge():
            element = menu(self.get(reverse("author-create"), self.admin))
        # the list entry too: /author/create/ is under /author/ (tracker A22, path-prefix rule)
        assert active_hrefs(element) == [reverse("author-list"), reverse("author-create")]
        (treeview_item,) = element.cssselect("li.menu-open")  # the parent of an active child is opened
        assert treeview_item.cssselect("ul.nav-treeview")

    def test_prefix_highlight_marks_detail_page(self):
        with bridge():
            element = menu(self.get(reverse("author-detail", kwargs={"pk": self.author.pk}), self.admin))
        assert active_hrefs(element) == [reverse("author-list")]

    def test_prefix_highlight_is_path_segment_based(self):
        """Review Focus 3: /auth/ is a string prefix of /author/1/detail/, not a path prefix."""
        with bridge("prefix"):
            element = menu(self.get(reverse("author-detail", kwargs={"pk": self.author.pk}), self.admin))
        assert hrefs(element) == ["/auth/", reverse("author-list")]
        assert active_hrefs(element) == [reverse("author-list")]

    def test_denied_node_is_left_out(self):
        """No view permission: the Authors list is left out, the create link the user may open stays."""
        with bridge():
            element = menu(self.get(reverse("shell"), self.make_user("add_author")))
        assert hrefs(element) == [reverse("author-create")]
        assert [li.text_content().strip() for li in element.cssselect("li.nav-header")] == ["Library"]

    def test_sidebar_empty_when_everything_denied(self):
        """Review Focus 1: anonymous and permissionless users get an empty sidebar, no stray header."""
        for user in (None, self.make_user()):
            with self.subTest(user=user), bridge():
                self.client.logout()
                element = menu(self.get(reverse("shell"), user))
                assert not element.cssselect("li.nav-header")
                assert not element.cssselect("a")

    def test_labels_are_escaped(self):
        """Review Focus 4."""
        with bridge("escaped"):
            response = self.get(reverse("shell"), self.admin)
        element = menu(response)
        assert not element.cssselect("b")
        html = lxml.html.tostring(element, encoding="unicode")
        assert html.count("A &amp; &lt;b&gt;") == 2

    def test_unresolvable_icon_falls_back(self):
        """Review Focus 5: an icon with no CSS class form renders with the host's fallback icon."""
        with bridge("icons"):
            element = menu(self.get(reverse("shell"), self.admin))
        (link,) = element.cssselect('a.nav-link[href="/unknown/"]')
        (icon,) = link.cssselect("i.nav-icon")
        assert icon.classes == {"nav-icon", "bi", "bi-circle"}

    def test_icon_classes(self):
        with bridge("icons"):
            element = menu(self.get(reverse("shell"), self.admin))
        (star,) = element.cssselect('a.nav-link[href="/star/"]')
        assert star.cssselect("i.nav-icon.bi.bi-star")
        (authors,) = element.cssselect(f'a.nav-link[href="{reverse("author-list")}"]')
        assert authors.cssselect("i.nav-icon.bi.bi-person-badge")  # the ViewSet's icon_header


def node(**kwargs):
    return ResolvedNode(**{"id": kwargs.get("label", "n"), **kwargs})


def test_sidebar_items_conversion():
    """Pure conversion: each of upstream's three activity fields marks a link; a group's own URL is not rendered."""
    from crud_views_experimental.navigation import ResolvedNavigation

    nodes = [
        node(label="Top", url="/top/", children=[node(label="Active", url="/a/", active=True)]),
        node(label="Section", url="/s/", active_ancestor=True),
        node(label="Current", url="/c/", current_page=True),
        node(label="Plain", url="/p/", icon="bi:star"),
        node(label="Group", children=[node(label="Deep", url="/d/")]),
    ]
    result = ResolvedNavigation(name="t", label="t", nodes=nodes, template="", node_content_template="")
    items = sidebar_items(result, RequestFactory().get("/elsewhere/"))
    assert items[0] == {"header": "Top"}
    assert items[1] == {"text": "Active", "href": "/a/", "active": True}
    assert items[2]["active"] is True and items[3]["active"] is True
    assert items[4] == {"text": "Plain", "href": "/p/", "icon": "bi bi-star", "active": False}
    assert items[5] == {"header": "Group"}
    assert items[6] == {"text": "Deep", "href": "/d/", "active": False}
    nested = [node(label="G", children=[node(label="Sub", children=[node(label="Leaf", url="/l/")])])]
    nested_result = ResolvedNavigation(name="n", label="n", nodes=nested, template="", node_content_template="")
    (_, submenu) = sidebar_items(nested_result, RequestFactory().get("/l/"))
    assert submenu["text"] == "Sub" and submenu["active"] is True
    assert submenu["submenu"] == [{"text": "Leaf", "href": "/l/", "active": True}]


class SidebarCheckTests(SimpleTestCase):
    """Checks E016-E019 for the sidebar bridge; silent without the setting."""

    def ids(self):
        from crud_views_adminlte.checks import check_sidebar_navigation

        return [message.id for message in check_sidebar_navigation()]

    def test_no_setting_no_message(self):
        assert self.ids() == []

    def test_valid_setup_no_message(self):
        with bridge():
            assert self.ids() == []

    def test_e016_experimental_app_missing(self):
        with bridge(), mock.patch.object(apps, "is_installed", lambda name: name != "crud_views_experimental"):
            assert self.ids() == ["crud_views_adminlte.E016"]

    def test_e017_unknown_navigation(self):
        from crud_views_adminlte.checks import check_sidebar_navigation

        with bridge("nope"):
            (message,) = check_sidebar_navigation()
        assert message.id == "crud_views_adminlte.E017"
        assert "'nope'" in message.msg and "CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION" in message.msg

    def test_e018_processor_missing(self):
        templates = copy.deepcopy(settings.TEMPLATES)
        with override_settings(
            TEMPLATES=templates, CRUD_VIEWS_NAVS=NAVS, CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION="main"
        ):
            assert self.ids() == ["crud_views_adminlte.E018"]

    def test_e018_processor_before_the_host(self):
        templates = templates_with_processor()
        processors = templates[0]["OPTIONS"]["context_processors"]
        processors.insert(0, processors.pop())
        with override_settings(
            TEMPLATES=templates, CRUD_VIEWS_NAVS=NAVS, CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION="main"
        ):
            assert self.ids() == ["crud_views_adminlte.E018"]

    def test_e019_owned_navigation(self):
        with bridge("owned"):
            assert self.ids() == ["crud_views_adminlte.E019"]
