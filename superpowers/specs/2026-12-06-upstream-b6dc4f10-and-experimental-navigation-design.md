# Adopt django-crud-views `main` @ `b6dc4f10`, with experimental navigation

Date: 2026-12-06. Previous sync: `95e3fb33` (2026-11-23). adminlte-django: unchanged at 0.3.3 (latest on PyPI).
Siblings that did the same today: CoreUI (`superpowers/specs/2026-12-06-adopt-upstream-b6dc4f10-design.md`,
`2026-12-06-card-action-emphasis-design.md`, `2026-12-02-experimental-navigation-design.md`) and Tabler (PR #10
`1adca30`, PR #14 `66fb8fa`). Read those for detail; this doc says where AdminLTE differs.

## Intent

Bring the theme and the Acme demo up to upstream `main` (the 1.0.0rc1 run-up, #407–#465) so the demo runs again, and
adopt upstream's experimental navigation the way Tabler and CoreUI did, so the three demos stay the same app and any
difference shows the theme. The maintainer chose to include navigation in this round (2026-12-06).

## Findings (measured 2026-12-06, nox `tests`/`examples` 3.15 x 6.1 against GitHub `main` @ `b6dc4f10`)

- Theme suite: 86 passed, no change needed.
- Demo: does not import. #457 renamed `OrderedUpDownPermissionRequired` → `OrderedDownViewPermissionRequired`, no alias
  (`example/catalog/views.py`). With only that rename applied in a scratch copy: 277 passed, `manage.py check
  --fail-level WARNING` clean.
- #442/#438: `ListViewFilterFormHelper` is public from `crud_views.lib.views`; the demo imports it from
  `crud_views.lib.views.list` (six files).
- The theme's own upstream imports (`ViewSet`, `crud_views.lib.exceptions`, `resolve_icon`, `get_libraries`,
  `register_*`) are on upstream's public lists. Test-only `_REGISTRY` use stays (as in CoreUI).
- Breadcrumbs (#419 stage 4): denied crumbs come with `url=None`; the C1 copy already renders those as text. C1-C11
  unaffected (no change to the files they name).
- #466 (phase 07.3, on branch `gsd/phase-07.3-…`, not yet on `main`): stock card actions unfilled, the lead card
  action a primary outline (`docs/reference/buttons.md#emphasis` on that branch). Here `card:primary` is filled
  `btn btn-sm btn-primary`. CoreUI adopted it ahead of merge.
- Experimental navigation (#423, #425 `crud_views_experimental`, #428, #430): not supported here yet. The roastery
  demo is identical to Tabler's state before its PR #10 (`roastery/views.py` differs by 6 lines, `forms.py`/`urls.py`
  not at all), so Tabler's demo changes port cleanly.
- No action: W352/W357 split, removed `crud_views/shared/config.html`, W111 (the theme's page passes), raised floors,
  German catalogues, canaries (upstream runs Tabler and CoreUI only).

## Goals

1. Demo green against `main`: the rename, public `ListViewFilterFormHelper` imports.
2. `card:primary` and any `card:primary:*` variant become `btn btn-sm btn-outline-primary` (upstream #466 value); a
   test asserts no filled `btn-primary` inside a card container.
3. **Theme support for experimental navigation**, opt-in, only with `crud_views_experimental` installed:
   class keys for the tree and top-bar slots, tree CSS on theme-owned classes, and a way to feed a named navigation
   into adminlte-django's sidebar (Design §2).
4. **Demo parity with Tabler**: main menu declared once in `example/config/navigation.py`, roast batches nested under
   their lot, lot NavBar, lot tree; same Python as Tabler, theme-specific markup only.
5. Tracker section for `b6dc4f10` with every disposition; new tracker entries for every new workaround; theme guide,
   demo docs and `CLAUDE.md` updated. `task test`, ruff, `uvx nox -s docs` green.

## Non-goals

- No change to `../django-crud-views`, `../django-crud-views-extensions`, the sibling themes, or adminlte-django.
- No floor change (`django-crud-views (>=0.30)`, `adminlte-django >=0.3.3,<0.4`); nox keeps installing `main`.
- No override of `adminlte/master.html` or any `adminlte/partials/*`.
- No AdminLTE treeview look for top-level groups (they stay `nav-header` sections, as today).
- No top-bar menu built from the navigation (the AdminLTE demo has no top-bar menu; the `top:*` keys are still
  registered for projects that render upstream's stock `navbar.html`).

## Anti-goals

- Copies of upstream's `crud_views_experimental/navigation/*.html`.
- Class keys registered without the app installed (upstream warns `crud_views.W362`).
- A menu that shows an entry the user cannot open, or hides one they can, beyond the behaviour changes Tabler accepted
  (listed in §3).
- Demo Python that differs from Tabler's for no theme reason.
- Breaking projects that use the theme's existing `viewset` menu entries: they keep working unchanged.

## Constraints

- CLAUDE.md fix order and tracker rule (next free IDs: `C12`, `A21`); `# tracker <ID>` at every workaround.
- adminlte-django builds the sidebar from `ADMINLTE["menu"]` through a filter chain whose `transform` maps one entry
  to one entry (`django_adminlte4/menu/builder.py`), and exposes it as the lazy context variable
  `adminlte_menu_sidebar` (`context_processors.adminlte`); `adminlte/partials/sidebar.html` loops over it and
  includes `menu-item.html`, which knows `header`, `submenu` (treeview), `href`, `icon`, `active`, `text`, `target`,
  `label`.
- App code in `example/` never imports `crud_views_adminlte` (settings may, as today).
- Tests run with `-n auto`.

## Approaches (sidebar bridge; picked by the maintainer: 1)

1. **Theme context processor (picked).** `crud_views_adminlte.context_processors.sidebar_navigation`, listed after
   `django_adminlte4.context_processors.adminlte`, replaces `adminlte_menu_sidebar` with the resolved named
   navigation converted to the host's entry shape. Host template unchanged, no override, no monkeypatching. With it
   on, the navigation owns the whole sidebar; `ADMINLTE["menu"]` still feeds the top bar.
2. **A `{"navigation": ..., "node": ...}` menu entry expanded by a filter.** Rejected: each top-level node is named
   twice, the duplication the feature removes.
3. **Override `adminlte/partials/sidebar.html`.** Rejected: last resort by convention, drifts with every host release.

Rename/imports/#466 have one sensible way each (CoreUI's; upstream deliberately has no alias).

## Design

### 1. Catch-up

- `example/catalog/views.py`: the rename. Six demo files import `ListViewFilterFormHelper` from
  `crud_views.lib.views`.
- `buttons.py`: `card:primary` → `btn btn-sm btn-outline-primary`, comment pointing at upstream #466 (on a branch,
  re-check at next sync; the theme owns the value, so nothing breaks if #466 changes). Visual check of Details on the
  customer cards in light and dark mode with the sienna primary; if `.btn-outline-primary` ignores `--bs-primary`
  (the A13 problem the demo fixed for `.btn-primary` in `example/static/acme/acme.css`), add the same treatment there
  under A13.

### 2. Theme support (`src/crud_views_adminlte/`)

**Class keys.** `ADMINLTE_BUTTON_CLASSES` gains the `experimental-navigation-tree:*` and `experimental-navigation-top:*`
keys (the full set upstream defines; Tabler and CoreUI register 18). `apps.py` registers through a
`theme_button_classes(is_installed)` helper with Tabler's name and signature, dropping `experimental-navigation-*`
without `crud_views_experimental` (and, as the siblings do, `workflow:*` without `crud_views_workflow`, if the theme
registers any). Values: Bootstrap navbar values for `top:*` (as the siblings); for `tree:*` CoreUI's set renamed to
`cv-adminlte-tree*` (wrapper keeps upstream's `cv-experimental-navigation-tree` marker), active row
`bg-primary-subtle text-primary-emphasis fw-semibold`.

**CSS** in `crud_views_adminlte.css`, only on `cv-adminlte-tree*` classes: the siblings' rules (text size, nested
indent that `.small`/`.list-unstyled` would beat (upstream #432, still open), row height/padding, toggle target,
hover from a `--bs-*` variable, active colour readable in dark mode), each with a tracker entry.

**Sidebar bridge** (`context_processors.py`, new):

- Setting (theme-owned): `CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION = "main"`, a name in `CRUD_VIEWS_NAVS`. Unset → the
  processor returns `{}` and the host's menu is untouched.
- Returns `{"adminlte_menu_sidebar": SimpleLazyObject(...)}`; resolving happens only when the sidebar renders (auth
  and error pages never pay). Resolution: upstream's public `resolve_navigation(name, NavigationContext(request=request))`
  (builder: confirm the public entry point in `crud_views_experimental.navigation.__all__`; no private import).
  Anonymous requests and requests without a user get an empty sidebar if the navigation resolves to nothing; no
  special case beyond what upstream's link check does.
- Conversion (one level of sections, deeper levels as treeviews):
  - top-level node with children → `{"header": label}` followed by its children as entries (a header carries no icon,
    so a group's icon is dropped);
  - link node → `{"text": label, "href": url, "icon": icon_class(icon)}`, plus `"active": True` when upstream sets
    `active`, `active_ancestor` or `current_page` (the three fields Tabler's `_menu_link.html` reads); otherwise no
    `active` key; `icon_class` is the existing one (C4);
  - nested node with children below top level → `{"text", "icon", "submenu": [...], "active": active_ancestor}`
    (host treeview; the group's own URL is not rendered, the same documented limit as the siblings);
  - a top-level node with both a URL and children: header + children, its URL not rendered (documented limit).
  - Empty groups never reach the bridge: upstream drops them, which also removes the demo's A14 `can` workaround and
    makes A10 moot for navigation menus.
- **Active state (maintainer's choice (a), 2026-12-06: no view is passed to the sidebar).** A context processor has
  only the request; upstream's `current_location()` returns `()` without `context.view`, so for CRUD nodes upstream
  reports only `current_page` (exact URL). The bridge then runs the converted entries through the host's public
  `django_adminlte4.menu.filters.ActiveFilter(request)`, which keeps an explicit `True` and marks the rest by URL
  prefix (`href` + `/*`), exactly as today's `ADMINLTE["menu"]` sidebar does, and marks a treeview parent active when a
  child is. *My call*: this keeps today's AdminLTE highlighting (detail/edit pages and URL-nested children mark their
  list's entry); no middleware, no page-template tag. Documented limit and tracker entry `A22` (or a C entry if the
  builder finds the gap is upstream's: section activity needs the view object), including where it differs from
  Tabler: highlighting follows the URL path, not the ViewSet ancestry.
- Labels are plain text in the host template (autoescaped); no `mark_safe`.
- `aria-current="page"` is not possible without the host template; recorded as a new tracker entry `A21` (sidebar
  only configurable through `ADMINLTE["menu"]` filters, one entry in → one out; no `aria-current`), status confirmed.
- System check `crud_views_adminlte.E016`: the setting names a navigation that is neither in `CRUD_VIEWS_NAVS` nor
  registered in code (`register_navigation`; *my call*), or the
  processor is missing / listed before the host's, or the app `crud_views_experimental` is not installed. (Builder may
  split it into E016-E018.)

**Theme tests** (`tests/crud_views_adminlte/test_navigation.py`): test settings add `crud_views_experimental`; keys
registered with the app and absent without it (fake `is_installed`); a resolved tree renders with theme classes and no
`data-bs-` outside what the theme already allows; the bridge's conversion (header, link, active from each of the three upstream fields, prefix
highlighting through `ActiveFilter` on a detail URL, nested treeview, denied node left out, icon classes); the processor is a no-op without the setting; the checks; the
installation-docs settings block (`test_docs.py`) updated together with `docs/installation.md`.

### 3. Demo (port of Tabler PR #10, `1adca30`)

- `settings.py`: `crud_views_experimental` after `crud_views`; `CRUD_VIEWS_NAVS = {"main": "config.navigation.main"}`;
  `CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION = "main"`; the theme's processor after `adminlte`. `ADMINLTE["menu"]` and
  `config/menu.py` are removed (the theme's `VIEWSET_FILTERS` stay listed, harmless, and documented as optional).
- `config/navigation.py`: Tabler's file, icon values in this demo's vocabulary (`config.icons` semantic names or
  `bi:` values, whatever the current `MENU` uses) and the docstring's rendering sentence.
- Roastery: Tabler's `forms.py`, `urls.py`, `views.py` (`lotbatch` ViewSet, `LotNavbarMixin`, `LotTreeMixin`,
  `FlatLotTreeMixin`), `navigation.py`, `config/showcode.py` (`navigation.py` in `APP_FILES`), ported unchanged
  except theme reasons. Templates re-written in AdminLTE/Bootstrap markup: `lot_page.html` (tree card `col-lg-3`,
  content `col-lg-9`, collapse toggle below lg with `data-bs-*`, `navigation.css` and `tree.js` only on tree pages),
  `lot_tree_node.html` (badges in Bootstrap `*-subtle` vocabulary), `session_detail.html` (Tabler's rearrangement),
  `static/acme/lot-tree.js`, `.acme-tree-stack` in `acme.css`.
- Accepted behaviour changes (Tabler's, as far as URL-prefix highlighting reaches them; the builder records the
  actual result per page in the drift notes): nested order/subscription pages mark Customers when their URL is under
  the customer's; nested lot pages mark Green lots, flat batch pages Roast batches; Users is gated by its node `permission="auth.view_user"`; Customers shows for
  every signed-in user (Tabler finding 45: the Guardian customer list passes the link check and scopes rows).
  `MenuPerRoleTests` (C7) is updated to those expectations.
- Tests: port Tabler's new roastery and dashboard tests with AdminLTE markup in the assertions; this repo's page
  sweeps must reach the `lotbatch` views.
- `dev/acme_example_drift.md` (new, maintainer notes): every `example/` path differing from Tabler after the port,
  with the reason; non-theme Python differences are fixed, not listed.

### 4. Docs and tracker

- `superpowers/notes/upstream-tracker.md`: dated section "Sync to `b6dc4f10` (2026-12-06)" with every disposition
  above, reference commit updated; new entries for the tree CSS rules, the bridge (`A21`), #466 adopted ahead of merge;
  status updates for A10/A14 (moot for navigation menus, still apply to `ADMINLTE["menu"]`).
- `docs/`: theme guide section "Experimental navigation" (install, setting, processor, conversion and its limits);
  `docs/installation.md` optional block; `docs/theme_internals.md` rows; demo page.
- `CLAUDE.md`: architecture line for `context_processors.py`, host setup line, tracker ID range.

### 5. Verification

`task test`, ruff, `uvx nox -s docs`, nox `tests`/`examples` 3.15 x 6.1 against `main`, local `migrate`. Browser pass
(as the tracker's procedure step 4): sidebar as alex, sam, kim, light/dark, 1280 and 375px; lot pages with tree and
NavBar; customer cards' Details outline; modal delete, a formset add/remove and a toggle (upstream changed six JS
files) with no console errors.

## Left to the builder

- Exact class values and CSS numbers (start from CoreUI/Tabler, adjust for AdminLTE).
- Whether checks are one id or several; the processor's module layout.
- Commit split and PR shape (one branch, one PR is the default).
