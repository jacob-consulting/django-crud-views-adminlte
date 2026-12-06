"""Feed a named experimental navigation (django-crud-views' ``crud_views_experimental``) into adminlte-django's sidebar.

Set ``CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION`` to a navigation name (``CRUD_VIEWS_NAVS`` or ``register_navigation``)
and list the processor **after** the host's, so its ``adminlte_menu_sidebar`` replaces the host's::

    "context_processors": [
        ...,
        "django_adminlte4.context_processors.adminlte",
        "crud_views_adminlte.context_processors.sidebar_navigation",
    ]

Without the setting the processor returns nothing and the host's ``ADMINLTE["menu"]`` sidebar is untouched.

tracker A21: the host's sidebar is configurable only through ``ADMINLTE["menu"]`` and its filters (one entry in, one
out; no way to feed a tree or set ``aria-current``), and its partials are not to be overridden; a context processor
that replaces the ``adminlte_menu_sidebar`` list is the one public seam. Upstream's tree is converted to the host's
item dicts: a top-level group becomes a ``header`` followed by its children, a deeper group a treeview ``submenu``
(a group's own URL is not rendered), a link ``text`` / ``href`` / ``icon``. Labels stay plain text (the host template
escapes them).

tracker A22: a context processor has the request, not the view, so upstream reports only ``current_page`` (exact URL)
for ViewSet nodes. The converted items then pass through the host's ``ActiveFilter``, which keeps an explicit
``active`` and marks the rest by URL path prefix (``href`` + ``/*``, path segments, not substrings), as the host's own
menu does: a detail or edit page marks its list's entry. Unlike the Tabler theme, highlighting follows the URL path,
not the ViewSet ancestry (a child ViewSet's pages mark the parent's entry only when their URLs are nested under it).
"""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.utils.functional import SimpleLazyObject

from .menu import icon_class

Item = dict[str, Any]

# crud_views_experimental is imported inside the functions: without the setting the app need not be installed.

#: The setting naming the navigation shown in the sidebar.
SETTING = "CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION"


def _base_item(node) -> Item:
    item: Item = {"text": node.label}
    icon = icon_class(node.icon)
    if icon is not None:
        item["icon"] = icon  # tracker A21: no class form → the host's fallback icon
    return item


def _entry(node) -> Item:
    """A node below the top level: a treeview for a group, a link otherwise."""
    item = _base_item(node)
    if node.children:
        item["submenu"] = [_entry(child) for child in node.children]
        if node.active or node.active_ancestor:
            item["active"] = True
    else:
        item["href"] = node.url
        if node.active or node.active_ancestor or node.current_page:
            item["active"] = True
    return item


def sidebar_items(result, request) -> list[Item]:
    """The host's sidebar items for a resolved navigation (``ResolvedNavigation``), active state included.

    Upstream leaves out denied nodes and groups left empty, so no header is ever emitted without entries.
    """
    from django_adminlte4.menu.filters import ActiveFilter

    items: list[Item] = []
    for node in result.nodes:
        if node.children:
            items.append({"header": node.label})  # tracker A21: a header has no icon and no link
            items.extend(_entry(child) for child in node.children)
        else:
            items.append(_entry(node))
    active = ActiveFilter(request)  # tracker A22: URL-prefix highlighting, as the host's own menu
    return [item if "header" in item else active.transform(item) for item in items]


def sidebar_navigation(request) -> dict[str, Any]:
    """Context processor: ``adminlte_menu_sidebar`` from the navigation named by the setting, built lazily."""
    name = getattr(settings, SETTING, None)
    if not name:
        return {}

    def build() -> list[Item]:
        from crud_views_experimental.navigation import NavigationContext, resolve_navigation

        # A request without a user (no AuthenticationMiddleware, a template rendered outside the request cycle) gets
        # an empty sidebar: upstream's link check reads request.user. Same rule as ViewSetGateFilter (menu.py).
        if not hasattr(request, "user"):
            return []

        return sidebar_items(resolve_navigation(name, NavigationContext(request=request)), request)

    return {"adminlte_menu_sidebar": SimpleLazyObject(build)}
