from django.apps import apps
from django.conf import settings
from django.core.checks import CheckMessage, Error, Tags, register
from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string

#: Apps whose templates the theme overrides: Django's app template loader takes the first app that has the template,
#: so the theme must be listed before each of them.
OVERRIDDEN_APPS = ("crud_views", "crud_views_object_detail")


@register(Tags.templates)
def check_app_order(app_configs=None, **kwargs) -> list[CheckMessage]:
    """Error when crud_views_adminlte comes after an app whose templates it overrides."""
    names = [config.name for config in apps.get_app_configs()]
    if "crud_views_adminlte" not in names:
        return []
    theme = names.index("crud_views_adminlte")
    before = [name for name in OVERRIDDEN_APPS if name in names and names.index(name) < theme]
    if not before:
        return []
    return [
        Error(
            f"crud_views_adminlte is listed in INSTALLED_APPS after {', '.join(map(repr, before))}: those apps' "
            "templates win over the theme's overrides (stock crud_views markup).",
            hint="List crud_views_adminlte before crud_views and crud_views_object_detail in INSTALLED_APPS.",
            id="crud_views_adminlte.E001",
        )
    ]


def _menu_entries(items, path="ADMINLTE['menu']"):
    """(location, item) of every ``viewset`` entry, submenus included."""
    for index, item in enumerate(items or []):
        if not isinstance(item, dict):
            continue
        location = f"{path}[{index}]"
        if "viewset" in item:
            yield location, item
        if isinstance(item.get("submenu"), list):
            yield from _menu_entries(item["submenu"], f"{location}['submenu']")


def _filter_classes(filters) -> list:
    classes = []
    for spec in filters or []:
        try:
            classes.append(import_string(spec) if isinstance(spec, str) else spec)
        except ImportError:
            continue  # the host reports its own broken filter paths when it builds the menu
    return classes


def _entry_errors(location: str, item: dict) -> list[CheckMessage]:
    from crud_views.lib.exceptions import ViewSetNotFoundError
    from crud_views.lib.viewset import ViewSet

    from crud_views_adminlte.menu import DEFAULT_VIEW

    name, key = item["viewset"], item.get("view", DEFAULT_VIEW)
    try:
        viewset = ViewSet.get_viewset(name)
    except ViewSetNotFoundError:
        return [
            Error(
                f"{location} names ViewSet {name!r}, which is not registered.",
                hint="Use the name= of a ViewSet whose views are in the URLconf.",
                id="crud_views_adminlte.E010",
            )
        ]
    if viewset.has_parent:
        return [
            Error(
                f"{location} names ViewSet {name!r}, a child of {viewset.parent.name!r}: its URLs need the parent's "
                "primary key, so it cannot be linked from the menu.",
                hint=f"Link the parent ViewSet {viewset.parent.name!r} instead; its pages link to the children.",
                id="crud_views_adminlte.E011",
            )
        ]
    if not (viewset.is_view_registered(key) or (key == "list" and viewset.is_view_registered("card"))):
        return [
            Error(
                f"{location} names view {key!r} of ViewSet {name!r}, which has no such view.",
                hint=f"Registered views: {', '.join(sorted(viewset.get_all_views())) or 'none'}.",
                id="crud_views_adminlte.E012",
            )
        ]
    if viewset.get_view_class(key).cv_object:
        return [
            Error(
                f"{location} names view {key!r} of ViewSet {name!r}, an object view: its URL needs a primary key, "
                "so it cannot be linked from the menu.",
                hint="Link a view without an object, such as 'list' or 'create'.",
                id="crud_views_adminlte.E015",
            )
        ]
    errors = []
    if not item.get("text"):
        # tracker C3: crud_views has no request-free label accessor for a ViewSet, so the entry names its own text
        errors.append(
            Error(
                f"{location} (ViewSet {name!r}) has no 'text': the menu link would have no label.",
                hint='Add "text", e.g. "text": _("Authors").',
                id="crud_views_adminlte.E014",
            )
        )
    return errors


@register(Tags.urls)
def check_menu(app_configs=None, **kwargs) -> list[CheckMessage]:
    """Errors for ``viewset`` entries in ``ADMINLTE["menu"]`` that would not resolve, and for a filter pipeline that
    would ignore them (the host would render ``href="#"`` links for every user)."""
    from django.urls import get_resolver, get_urlconf
    from django_adminlte4.conf import get_config
    from django_adminlte4.menu.filters import HrefFilter

    from crud_views_adminlte.menu import ViewSetGateFilter, ViewSetHrefFilter

    config = get_config()
    entries = list(_menu_entries(config.get("menu")))
    if not entries:
        return []
    get_resolver(get_urlconf()).url_patterns  # noqa: B018 - import the URLconf, which registers the ViewSets (tracker C5)

    errors: list[CheckMessage] = []
    filters = _filter_classes(config.get("filters"))
    href = [i for i, klass in enumerate(filters) if isinstance(klass, type) and issubclass(klass, ViewSetHrefFilter)]
    host = [i for i, klass in enumerate(filters) if isinstance(klass, type) and issubclass(klass, HrefFilter)]
    gate = any(isinstance(klass, type) and issubclass(klass, ViewSetGateFilter) for klass in filters)
    if not href or (host and min(host) < min(href)) or not gate:
        errors.append(
            Error(
                "ADMINLTE['menu'] has 'viewset' entries, but ADMINLTE['filters'] does not run ViewSetHrefFilter "
                'before HrefFilter and ViewSetGateFilter: the entries would render as href="#" for every user.',
                hint="Set ADMINLTE['filters'] = [*VIEWSET_FILTERS, *DEFAULT_FILTERS] (crud_views_adminlte.menu, "
                "django_adminlte4.conf).",
                id="crud_views_adminlte.E013",
            )
        )
    for location, item in entries:
        errors.extend(_entry_errors(location, item))
    return errors


HOST_PROCESSOR = "django_adminlte4.context_processors.adminlte"
BRIDGE_PROCESSOR = "crud_views_adminlte.context_processors.sidebar_navigation"


def _context_processors() -> list[str]:
    """The DjangoTemplates backends' ``context_processors``, in order, one backend after the other."""
    processors: list[str] = []
    for backend in settings.TEMPLATES:
        if backend.get("BACKEND") == "django.template.backends.django.DjangoTemplates":
            processors.extend(backend.get("OPTIONS", {}).get("context_processors", []))
    return processors


@register(Tags.templates)
def check_sidebar_navigation(app_configs=None, **kwargs) -> list[CheckMessage]:
    """Errors for a sidebar navigation setting that would fail or be ignored when a page renders."""
    from crud_views_adminlte.context_processors import SETTING

    name = getattr(settings, SETTING, None)
    if not name:
        return []
    if not apps.is_installed("crud_views_experimental"):
        return [
            Error(
                f"{SETTING} is set, but crud_views_experimental is not in INSTALLED_APPS.",
                hint="Add 'crud_views_experimental' to INSTALLED_APPS, or remove the setting.",
                id="crud_views_adminlte.E016",
            )
        ]
    errors: list[CheckMessage] = []
    from crud_views_experimental.navigation import get_navigation

    try:
        navigation = get_navigation(name)
    except (ImproperlyConfigured, ImportError) as exc:
        errors.append(
            Error(
                f"{SETTING} = {name!r} does not name a navigation: {exc}",
                hint="Use a key of CRUD_VIEWS_NAVS or a name given to register_navigation().",
                id="crud_views_adminlte.E017",
            )
        )
    else:
        if navigation.viewset is not None:
            errors.append(
                Error(
                    f"{SETTING} = {name!r} names a navigation with an owner (viewset={navigation.viewset!r}): a "
                    "context processor has no view or root to resolve the owner from, so every page would raise "
                    "ImproperlyConfigured.",
                    hint="Declare the navigation without viewset=; give its nodes viewset= / key= instead.",
                    id="crud_views_adminlte.E019",
                )
            )
    processors = _context_processors()
    if BRIDGE_PROCESSOR not in processors or (
        HOST_PROCESSOR in processors and processors.index(BRIDGE_PROCESSOR) < processors.index(HOST_PROCESSOR)
    ):
        errors.append(
            Error(
                f"{SETTING} is set, but {BRIDGE_PROCESSOR!r} is not a context processor after {HOST_PROCESSOR!r}: "
                "the sidebar would stay the host's ADMINLTE['menu'].",
                hint=f"List {BRIDGE_PROCESSOR!r} after {HOST_PROCESSOR!r} in the DjangoTemplates "
                "OPTIONS['context_processors'].",
                id="crud_views_adminlte.E018",
            )
        )
    return errors
