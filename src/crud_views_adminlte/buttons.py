"""AdminLTE 4 (Bootstrap 5.3) classes for django-crud-views' button class table, registered from ready().

The key set is every key of ``crud_views.lib.button_classes.DEFAULT_BUTTON_CLASSES`` (so each has a deliberate
value, ``bulk:*`` and the structural ``*-tag``/``*-label`` keys included) plus the workflow keys, which are only
registered when ``crud_views_workflow`` is installed. AdminLTE ships no button classes of its own, so every value is a
plain Bootstrap 5.3 class, picked in the browser on the demo's list, card, detail, form, manage and workflow pages in
light and dark mode. How the CoreUI theme's values translate:

- ``btn-ghost-*`` does not exist in Bootstrap: ``btn-outline-*`` stands in.
- ``cv-coreui-icon-btn`` (square icon buttons) is the same button classes plus ``px-2``; no theme CSS.
- Upstream's ``btn-xs`` / ``btn-group-xs`` are not Bootstrap classes: ``btn-sm`` and a gap-spaced flex row.
- ``nav nav-underline-border`` (CoreUI) is Bootstrap 5.3's ``nav nav-underline`` (upstream's default is pills; the
  underline reads as section tabs under the owner's heading on AdminLTE's plain content header), with its own 1rem gap.
- AdminLTE borders, pads and spaces every ``<fieldset>`` (tracker A15): the button rows crud_views renders as
  fieldsets (``context``/``list:container``, ``formset:container``, ``card-order:container``) add
  ``border-0 p-0 m-0``. Form sections keep AdminLTE's boxed fieldset, and its legend style, so ``conditional:legend``
  and ``formset:legend`` stay empty.
- AdminLTE floats ``.card-title`` left with no margin (tracker A17): ``card:title`` adds ``float-none mb-1``.
- The manage legend names fixed colours ("Blue: required permission · Magenta: required group"), so neither may be
  ``primary``. ``manage:badge-permission`` is the theme's ``cv-adminlte-badge-blue`` (``--bs-blue``, solid;
  ``crud_views_adminlte.css``, tracker A6); ``manage:badge-group`` keeps upstream's ``cv-manage-badge-group``, solid
  magenta from upstream's manage.css.
- Subtle badges ``bg-*-subtle text-*-emphasis`` are valid Bootstrap 5.3 and used as in CoreUI.
"""

from collections.abc import Callable

ADMINLTE_BUTTON_CLASSES: dict[str, str | None] = {
    "workflow:badge-primary": "badge bg-primary-subtle text-primary-emphasis",
    "workflow:badge-secondary": "badge bg-secondary-subtle text-secondary-emphasis",
    "workflow:badge-success": "badge bg-success-subtle text-success-emphasis",
    "workflow:badge-danger": "badge bg-danger-subtle text-danger-emphasis",
    "workflow:badge-warning": "badge bg-warning-subtle text-warning-emphasis",
    "workflow:badge-info": "badge bg-info-subtle text-info-emphasis",
    "workflow:badge-light": "badge bg-light-subtle text-light-emphasis",
    "workflow:badge-dark": "badge bg-dark-subtle text-dark-emphasis",
    "workflow:transition-primary": "btn btn-primary",
    "workflow:transition-secondary": "btn btn-secondary",
    "workflow:transition-success": "btn btn-success",
    "workflow:transition-danger": "btn btn-danger",
    "workflow:transition-warning": "btn btn-warning",
    "workflow:transition-info": "btn btn-info",
    "workflow:transition-light": "btn btn-light",
    "workflow:transition-dark": "btn btn-dark",
    "workflow:history-table": "table align-middle",
    "heading:size-1": "h1",
    "heading:size-2": "h2",
    "heading:size-3": "h3",
    "heading:size-4": "h4",
    "heading:size-5": "h5",
    "heading:size-6": "h6",
    "heading:icon-host": "{name_class}",
    "heading:icon-inline": "me-2",
    "heading-page:icon-inline": "",
    "heading-modal:icon-inline": "",
    "context:primary": "btn btn-primary",
    "context:secondary": "btn btn-outline-secondary",
    "context:tertiary": "btn btn-outline-secondary",
    "context:danger": "btn btn-outline-danger",
    "list:primary": "btn btn-sm btn-outline-primary",
    "list:secondary": "btn btn-sm btn-outline-secondary",
    "list:tertiary": "btn btn-sm btn-outline-secondary",
    "list:danger": "btn btn-sm btn-outline-danger",
    # upstream #466 (phase 07.3, not yet on main): the lead card action is an outline; theme-owned value
    "card:primary": "btn btn-sm btn-outline-primary",
    "card:secondary": "btn btn-sm btn-outline-secondary",
    "card:tertiary": "btn btn-sm btn-outline-secondary",
    "card:danger": "btn btn-sm btn-outline-danger",
    "context:container": "d-flex flex-wrap gap-2 border-0 p-0 m-0",  # tracker A15
    "list:container": "d-flex flex-nowrap justify-content-end gap-1 border-0 p-0 m-0",  # tracker A15
    "card:container": "d-flex flex-wrap gap-2",
    "context:container-list": None,
    "list:container-list": None,
    "card:container-list": None,
    "context:container-item": "",
    "list:container-item": "",
    "card:container-item": "",
    "context:container-single": "container",
    "list:container-single": "container",
    "card:container-single": "container",
    "context:container-tag": "fieldset",
    "list:container-tag": "fieldset",
    "card:container-tag": "div",
    "context:container-label": "Actions",
    "list:container-label": "Actions",
    "card:container-label": None,
    "context:menu-toggle": "btn btn-outline-secondary",
    "list:menu-toggle": "btn btn-sm btn-outline-secondary",
    "card:menu-toggle": "btn btn-sm btn-outline-secondary",
    "context:menu-wrapper": "dropdown",
    "list:menu-wrapper": "dropdown",
    "card:menu-wrapper": "dropdown",
    "menu:item": "dropdown-item",
    "form:submit": "btn btn-primary",
    "form:cancel": "btn btn-outline-secondary",
    "form:delete": "btn btn-danger",
    "form:filter-submit": "btn btn-primary",
    "form:filter-reset": "btn btn-outline-secondary",
    "form:actions": "d-flex flex-wrap gap-2",
    "form:filter-actions": "d-flex flex-wrap gap-1",
    "form:column-1": "col-md-1",
    "form:column-2": "col-md-2",
    "form:column-3": "col-md-3",
    "form:column-4": "col-md-4",
    "form:column-5": "col-md-5",
    "form:column-6": "col-md-6",
    "form:column-7": "col-md-7",
    "form:column-8": "col-md-8",
    "form:column-9": "col-md-9",
    "form:column-10": "col-md-10",
    "form:column-11": "col-md-11",
    "form:column-12": "col-md-12",
    "form:cancel-tag": "button",
    "conditional:legend": "",
    "formset:legend": "",
    "formset:control": "btn btn-outline-secondary",
    "formset:container": "btn-group border-0 p-0 m-0",  # tracker A15
    "formset:control-danger": "btn btn-outline-danger",
    "card-order:toggle": "btn btn-outline-secondary",
    "card-order:container": "btn-group border-0 p-0 m-0",  # tracker A15
    "navbar:wrapper": "cv-navbar mb-3",
    "navbar:identity": "cv-navbar-identity mb-2 fw-medium mw-100 text-break",
    "navbar:nav": "nav nav-underline flex-wrap",
    "navbar:item": "nav-item mw-100",
    "navbar:link": "nav-link d-flex align-items-center mw-100 text-break gap-2",
    "navbar:link-active": "active",
    # django-crud-views #393. The host's page owns the <ol> (tracker C1), so breadcrumb:list is never rendered; it keeps
    # upstream's value. The items use the Bootstrap classes the host's own breadcrumb uses.
    "breadcrumb:list": "breadcrumb",
    "breadcrumb:item": "breadcrumb-item",
    "breadcrumb:item-active": "active",
    # Bulk toolbar buttons by the destination's cv_action_variant (django-crud-views #400, tracker C11): a page-level
    # button row like the context toolbar, so the same values. Labelled by default (bulk label mode "both").
    "bulk:primary": "btn btn-primary",
    "bulk:secondary": "btn btn-outline-secondary",
    "bulk:tertiary": "btn btn-outline-secondary",
    "bulk:danger": "btn btn-outline-danger",
    "bulk:primary:icon": "btn btn-primary px-2",
    "bulk:secondary:icon": "btn btn-outline-secondary px-2",
    "bulk:tertiary:icon": "btn btn-outline-secondary px-2",
    "bulk:danger:icon": "btn btn-outline-danger px-2",
    "bulk:toolbar": "mb-3",
    "bulk:controls": "d-flex align-items-center gap-3 mb-2",
    "bulk:select-all": "form-check mb-0",
    "bulk:checkbox": "form-check-input",
    "bulk:actions": "d-flex flex-wrap gap-2",
    "bulk:card-cell": "position-relative",
    "bulk:card-select": "form-check-input position-absolute top-0 start-0 translate-middle z-1",
    "context:active": "active",
    "list:active": "active",
    "card:active": "active",
    "menu:active": "active",
    "card-order:active": "active",
    "card:flex": "flex-grow-1",
    "card:root": "card mb-4",
    "card:body": "card-body",
    "card:title": "card-title float-none mb-1",  # tracker A17
    "alert:error": "alert alert-danger",
    "alert:warning": "alert alert-warning",
    "alert:success": "alert alert-success",
    "alert:info": "alert alert-info",
    "alert:debug": "alert alert-secondary",
    "alert:dismissible": "alert-dismissible fade show",
    "alert:close": "btn-close",
    "context:hidden-label": "visually-hidden",
    "list:hidden-label": "visually-hidden",
    "card:hidden-label": "visually-hidden",
    "form:hidden-label": "visually-hidden",
    "pagination:hidden-label": "visually-hidden",
    "context:icon-host": "{name_class}",
    "list:icon-host": "{name_class}",
    "card:icon-host": "{name_class}",
    "menu:icon-host": "{name_class}",
    "form:icon-host": "{name_class}",
    "language:toggle": "btn btn-outline-secondary",
    "object-detail:property-detail": "btn btn-link p-0 ms-1 align-baseline text-muted",
    "manage:badge-model": "badge bg-secondary-subtle text-secondary-emphasis",
    "manage:badge-resource": "badge bg-info-subtle text-info-emphasis",
    "manage:badge-objects": "badge border border-secondary-subtle text-body-secondary",
    "manage:badge-permission": "badge cv-adminlte-badge-blue",  # tracker A6
    "manage:badge-group": "badge cv-manage-badge-group",
    "manage:badge-policy-global": "badge bg-success-subtle text-success-emphasis",
    "manage:badge-policy-strict": "badge bg-success-subtle text-success-emphasis",
    "manage:badge-policy-na": "badge bg-secondary-subtle text-secondary-emphasis",
    "manage:row-default": "cv-manage-default",
    "manage:help": "btn btn-sm btn-outline-secondary",
    "manage:trace-allowed": "badge bg-success-subtle text-success-emphasis",
    "manage:trace-denied": "badge bg-danger-subtle text-danger-emphasis",
    "manage:trace-not-found": "badge bg-warning-subtle text-warning-emphasis",
    "manage:trace-login-redirect": "badge bg-warning-subtle text-warning-emphasis",
    "manage:trace-error": "badge bg-warning-subtle text-warning-emphasis",
    "manage:trace-no-such-route": "badge bg-warning-subtle text-warning-emphasis",
    "manage:trace-passed": "badge bg-success-subtle text-success-emphasis",
    "manage:trace-skipped": "badge bg-secondary-subtle text-secondary-emphasis",
    "manage:trace-not-reached": "badge bg-secondary-subtle text-secondary-emphasis",
    "manage:trace-not-evaluated": "badge bg-warning-subtle text-warning-emphasis",
    "context:primary:icon": "btn btn-primary px-2",
    "context:secondary:icon": "btn btn-outline-secondary px-2",
    "context:tertiary:icon": "btn btn-outline-secondary px-2",
    "context:danger:icon": "btn btn-outline-danger px-2",
    "list:primary:icon": "btn btn-sm btn-outline-primary px-2",
    "list:secondary:icon": "btn btn-sm btn-outline-secondary px-2",
    "list:tertiary:icon": "btn btn-sm btn-outline-secondary px-2",
    "list:danger:icon": "btn btn-sm btn-outline-danger px-2",
    "card:primary:icon": "btn btn-sm btn-outline-primary px-2",
    "card:secondary:icon": "btn btn-sm btn-outline-secondary px-2",
    "card:tertiary:icon": "btn btn-sm btn-outline-secondary px-2",
    "card:danger:icon": "btn btn-sm btn-outline-danger px-2",
    # Experimental navigation (django-crud-views' crud_views_experimental app). Registered only when that app is
    # installed, see theme_button_classes(). The top:* values serve projects that use upstream's stock navbar.html; the
    # tree keys carry the theme's cv-adminlte-tree* classes, which crud_views_adminlte.css sizes (tracker A23).
    # AdminLTE has no ghost buttons: the toggle is a small link-styled button.
    "experimental-navigation-top:wrapper": "cv-experimental-navigation-top",
    "experimental-navigation-top:list": "navbar-nav",
    "experimental-navigation-top:item": "nav-item dropdown",
    "experimental-navigation-top:link": "nav-link",
    "experimental-navigation-top:dropdown-link": "dropdown-item",
    "experimental-navigation-top:link-active": "active",
    "experimental-navigation-top:link-section": "active",
    "experimental-navigation-top:toggle": "nav-link dropdown-toggle",
    "experimental-navigation-top:group": "dropdown-header",
    "experimental-navigation-top:dropdown": "dropdown-menu",
    "experimental-navigation-tree:wrapper": "cv-experimental-navigation-tree cv-adminlte-tree",
    "experimental-navigation-tree:list": "list-unstyled mb-0 cv-adminlte-tree-list",
    "experimental-navigation-tree:item": "position-relative cv-adminlte-tree-item",
    "experimental-navigation-tree:link": (
        "d-flex align-items-center gap-2 rounded px-2 py-1 text-decoration-none cv-adminlte-tree-row"
    ),
    "experimental-navigation-tree:link-active": "bg-primary-subtle text-primary-emphasis fw-semibold",
    "experimental-navigation-tree:link-section": "fw-semibold",
    "experimental-navigation-tree:toggle": "btn btn-sm btn-link link-secondary p-1 cv-adminlte-tree-toggle",
    "experimental-navigation-tree:group": "text-uppercase text-body-secondary small fw-medium cv-adminlte-tree-row",
}


def theme_button_classes(is_installed: Callable[[str], bool]) -> dict[str, str | None]:
    """The class table to register: the workflow and experimental navigation keys only when their app is installed
    (upstream registers their defaults only then, so a key for an absent app has no upstream key to extend)."""
    classes = dict(ADMINLTE_BUTTON_CLASSES)
    if not is_installed("crud_views_workflow"):
        classes = {key: value for key, value in classes.items() if not key.startswith("workflow:")}
    if not is_installed("crud_views_experimental"):
        classes = {key: value for key, value in classes.items() if not key.startswith("experimental-navigation-")}
    return classes
