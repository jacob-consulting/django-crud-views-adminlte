# Adopt django-crud-views `b6dc4f10` with experimental navigation — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The theme and the Acme demo run against django-crud-views `main` @ `b6dc4f10`, and the theme supports
upstream's experimental navigation, including feeding a named navigation into adminlte-django's sidebar.

**Architecture:** Catch-up fixes in the demo and one class key; experimental-navigation class keys and tree CSS
registered only with `crud_views_experimental` installed; a theme context processor that replaces the host's
`adminlte_menu_sidebar` with a resolved navigation converted to host menu entries (active state finished by the host's
own `ActiveFilter`); the demo ports Tabler PR #10 (`1adca30` in `../django-crud-views-tabler`).

**Tech Stack:** Python 3.15 / Django 6.1, django-crud-views `main` (incl. `crud_views_experimental`), adminlte-django
0.3.3 (`django_adminlte4`), Bootstrap 5.3 / Bootstrap Icons, pytest + pytest-django + xdist, lxml for HTML asserts.

**Spec:** `superpowers/specs/2026-12-06-upstream-b6dc4f10-and-experimental-navigation-design.md`

## Global Constraints

- Branch `feat/upstream-b6dc4f10-navigation` (exists, holds the spec commit). One PR at the end.
- Before every `uv`/`uvx`: `unset VIRTUAL_ENV`. Suites run `-n auto`.
- Theme: `uv run pytest -n auto tests/crud_views_adminlte --ds tests.crud_views_adminlte.settings`; demo:
  `cd example && uv run pytest -n auto`; `cd example && uv run python manage.py check --fail-level WARNING` clean.
- `uv run ruff format . && uv run ruff check .` before every commit (line length 120).
- Upstream tracker rule: every override, theme CSS rule or workaround gets an entry in
  `superpowers/notes/upstream-tracker.md` **in the same commit** and a `# tracker <ID>` / `{# tracker <ID> #}` /
  `/* tracker <ID> */` comment. Next free IDs: `C12`, `A21`. This plan assigns: `A21` (sidebar only through
  `ADMINLTE["menu"]` filters; no `aria-current`), `A22` (sidebar highlighting by URL path, not ViewSet ancestry),
  `A23` onward for tree CSS rules if they are not covered by one entry (one entry "tree CSS" is fine).
- No override of `adminlte/master.html` or `adminlte/partials/*`; no copy of `crud_views_experimental/navigation/*.html`;
  no monkeypatching. No change to sibling repos or floors.
- App code in `example/` never imports `crud_views_adminlte` (settings may).
- Class keys `experimental-navigation-*` are registered only when `crud_views_experimental` is installed.
- The local `../django-crud-views` checkout is on `gsd/phase-07.3-…` (main + #466 work); it must pass too, and nox
  tests GitHub `main`.

## Review Focus

1. A navigation whose every node is denied to the user (anonymous, or a user with no permissions): the sidebar renders
   empty, no exception, no stray header. → Task 3 `test_sidebar_empty_when_everything_denied`.
2. Pages rendered without the processor's setting, or with `crud_views_experimental` absent: the host's own
   `ADMINLTE["menu"]` sidebar is unchanged. → Task 3 `test_processor_is_a_noop_without_setting`.
3. A detail/edit URL under a list's path highlights that list's entry, and only it (prefix rule, not substring:
   `/order/` must not light up on `/orders/`). → Task 3 `test_prefix_highlight_is_path_segment_based`.
4. Node labels with HTML characters (`<`, `&`) render escaped in the sidebar. → Task 3 `test_labels_are_escaped`.
5. A node icon that resolves to no CSS class (unknown value, non-font renderer): the entry still renders, with the
   host's fallback icon, instead of failing. → Task 3 `test_unresolvable_icon_falls_back`.

---

### Task 1: Catch-up (rename, public imports, card Details as outline)

**Files:**
- Modify: `example/catalog/views.py` (import list ~l.23, class at ~l.277), `example/sales/views/customers.py`,
  `example/sales/views/orders.py`, `example/sales/views/subscriptions.py`, `example/showcase/views.py`,
  `example/roastery/views.py`, `example/catalog/views.py` (the `ListViewFilterFormHelper` import)
- Modify: `src/crud_views_adminlte/buttons.py:62` (`card:primary`)
- Test: `tests/crud_views_adminlte/test_theme.py`
- Modify: `superpowers/notes/upstream-tracker.md`

- [ ] **Step 1:** Write `test_card_lead_action_is_an_outline` in `test_theme.py`: render a card list page of the
  testapp (find the existing card-list test there and reuse its URL/fixture); assert the Details link's class list
  contains `btn-outline-primary` and that no element inside `card:container` has class `btn-primary`; also assert
  `get_button_classes()["card:primary"] == "btn btn-sm btn-outline-primary"`.
- [ ] **Step 2:** Run it; expect FAIL (`btn btn-sm btn-primary`).
- [ ] **Step 3:** `buttons.py`: `"card:primary": "btn btn-sm btn-outline-primary",  # upstream #466 (phase 07.3, not
  yet on main): the lead card action is an outline; theme-owned value`. Check for `card:primary:*` variant keys and
  give them the same outline.
- [ ] **Step 4:** Demo: `OrderedUpDownPermissionRequired` → `OrderedDownViewPermissionRequired` (import and
  `CategoryDownView` base); every `from crud_views.lib.views.list import ListViewFilterFormHelper` →
  `from crud_views.lib.views import ListViewFilterFormHelper` (merge into an existing `crud_views.lib.views` import
  where one exists).
- [ ] **Step 5:** Run theme suite, demo suite, `manage.py check --fail-level WARNING`; all green (demo 277).
- [ ] **Step 6:** Tracker: new top section `## Sync to b6dc4f10 (2026-12-06)` with the dispositions from the spec's
  Findings (rename, imports, #466 adopted ahead of merge with "re-check at next sync", breadcrumb `url=None` already
  handled by C1, no-action list); update the "Reference commits" line to `b6dc4f10`. Navigation items are added by
  later tasks.
- [ ] **Step 7:** ruff, commit `fix: follow upstream b6dc4f10 (ordered-view rename, public imports, #466 card outline)`.

### Task 2: Experimental-navigation class keys and tree CSS

**Files:**
- Modify: `src/crud_views_adminlte/buttons.py` (keys + helper), `src/crud_views_adminlte/apps.py`
- Modify: `src/crud_views_adminlte/static/crud_views_adminlte/crud_views_adminlte.css`
- Modify: `tests/crud_views_adminlte/settings.py` (`"crud_views_experimental"` right after
  `"crud_views.apps.CrudViewsConfig"`)
- Create: `tests/crud_views_adminlte/test_navigation.py`
- Modify: `superpowers/notes/upstream-tracker.md`

**Interfaces:**
- Produces: `theme_button_classes(is_installed: Callable[[str], bool]) -> dict[str, str | None]` in `buttons.py`
  (same name/signature as CoreUI's `src/crud_views_coreui/buttons.py:166`): `ADMINLTE_BUTTON_CLASSES` minus `workflow:*`
  without `crud_views_workflow` and minus `experimental-navigation-*` without `crud_views_experimental`.
  CSS classes `cv-adminlte-tree`, `cv-adminlte-tree-list`, `cv-adminlte-tree-item`, `cv-adminlte-tree-row`,
  `cv-adminlte-tree-toggle`.

- [ ] **Step 1:** Tests in `test_navigation.py`, modelled on Tabler's `tests/crud_views_tabler/test_navigation.py`
  (read it): `test_experimental_keys_only_with_the_app` (fake `is_installed` returning False → no key starts with
  `experimental-navigation-`; True → all 18 present), `test_experimental_keys_are_registered`
  (`get_button_classes()` holds the theme values), `test_tree_renders_with_theme_classes` (declare a small
  `Navigation` over a testapp ViewSet, resolve with a `RequestFactory` request + superuser, `render()`; assert
  `cv-adminlte-tree` on the wrapper, `cv-adminlte-tree-row` on links, `bg-primary-subtle` on the active link),
  `test_tree_css_styles_theme_classes_only` (the CSS file's tree rules select `.cv-adminlte-tree*` and contain no
  `.cv-experimental-navigation-tree ` descendant path).
- [ ] **Step 2:** Run; expect FAIL (keys absent).
- [ ] **Step 3:** Keys: the 10 `experimental-navigation-top:*` values exactly as CoreUI's (`buttons.py:143-152`
  there); the 8 `tree:*` as CoreUI's with `cv-coreui-` → `cv-adminlte-` and the toggle
  `btn btn-sm btn-link link-secondary p-1 cv-adminlte-tree-toggle` (AdminLTE has no ghost buttons). `apps.py`
  registers `theme_button_classes(self.apps.is_installed)` instead of the inline dict comprehension.
- [ ] **Step 4:** CSS: port CoreUI's tree block (`../django-crud-views-coreui/src/crud_views_coreui/static/
  crud_views_coreui/crud_views_coreui.css`, the `cv-coreui-tree` rules) with `--cui-*` → `--bs-*` and class renames;
  hover background `var(--bs-tertiary-bg)`. Each rule block carries `/* tracker A23 */` (one entry: "upstream's tree
  defaults are visual CSS in `:where()`; AdminLTE needs its own density, indent (upstream #432) and hover").
- [ ] **Step 5:** Run theme suite; green (the existing registration tests must still pass).
- [ ] **Step 6:** Tracker entry A23; ruff; commit `feat(theme): experimental navigation class keys and tree CSS`.

### Task 3: Sidebar bridge (context processor)

**Files:**
- Create: `src/crud_views_adminlte/context_processors.py`
- Test: `tests/crud_views_adminlte/test_navigation.py` (new class `SidebarBridgeTests`)
- Modify: `tests/crud_views_adminlte/testapp/` (a `navigation.py` with a test `Navigation`) and test settings only
  inside the tests via `override_settings` (the global test settings do **not** set the sidebar setting, so Review
  Focus 2 holds for every other test).

**Interfaces:**
- Consumes: `icon_class(value: str | None) -> str | None` (`crud_views_adminlte.menu`);
  `crud_views_experimental.navigation.resolve_navigation(name, context)`, `NavigationContext(request=...)`;
  `django_adminlte4.menu.filters.ActiveFilter(request).transform(item)`.
- Produces: `SETTING = "CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION"`;
  `sidebar_items(result: ResolvedNavigation, request) -> list[dict]` (pure conversion + `ActiveFilter`);
  `sidebar_navigation(request) -> dict` (the processor: `{}` without the setting, else
  `{"adminlte_menu_sidebar": SimpleLazyObject(lambda: sidebar_items(resolve_navigation(name,
  NavigationContext(request=request)), request))}`).

Conversion rules (`sidebar_items`), decided in the spec:
- top-level node with children → `{"header": label}` then its children converted at level 1 (header icon dropped);
- link node (has `url`) → `{"text": label, "href": url}` + `"icon": icon_class(icon)` when not None +
  `"active": True` when `active or active_ancestor or current_page`; no `active` key otherwise;
- node with children below top level → `{"text": label, "submenu": [...]}` (+ icon); its own URL not rendered;
- top-level node with URL and children → header + children (URL not rendered);
- then every item passes through `ActiveFilter(request).transform` (keeps explicit `True`, prefix-matches the rest,
  marks treeview parents with an active child). Headers pass through unchanged.

- [ ] **Step 1:** Tests (`SidebarBridgeTests`, client-based where they render, using a test URLconf page that extends
  the host's `adminlte/page.html`, or the testapp's list page):
  - `test_processor_is_a_noop_without_setting` — without the setting the sidebar equals the host's `ADMINLTE["menu"]`
    rendering (same hrefs as before).
  - `test_group_becomes_header_and_links_follow` — headers' text and link order/hrefs match the navigation.
  - `test_nested_group_becomes_treeview` — `li > ul.nav-treeview` holds the grandchildren.
  - `test_current_page_link_is_active` and `test_prefix_highlight_marks_detail_page` (detail URL of the testapp
    ViewSet marks its list entry `active`).
  - `test_prefix_highlight_is_path_segment_based` (Review Focus 3).
  - `test_denied_node_is_left_out` (user without the ViewSet's view permission) and
    `test_sidebar_empty_when_everything_denied` (anonymous / no permissions: no `nav-header`, no links, 200).
  - `test_labels_are_escaped` (label `"A & <b>"` → `&amp;` and `&lt;b&gt;` in the HTML).
  - `test_unresolvable_icon_falls_back` (icon `"no-such-icon"` → `bi bi-circle` from the host template).
  - `test_icon_classes` (a `bi:` value and a ViewSet header icon become `bi bi-<name>`).
- [ ] **Step 2:** Run; FAIL (module missing).
- [ ] **Step 3:** Implement `context_processors.py` (module docstring states: tracker A21 why a processor, A22 the
  highlighting rule and where it differs from Tabler; the processor must come after
  `django_adminlte4.context_processors.adminlte`). Imports of `crud_views_experimental` inside functions.
- [ ] **Step 4:** Run theme suite; green.
- [ ] **Step 5:** Tracker entries A21 and A22 (status confirmed; workaround location `context_processors.py`;
  A10/A14 status note: moot for navigation-fed sidebars); ruff; commit
  `feat(theme): feed a named experimental navigation into the AdminLTE sidebar`.

### Task 4: System checks for the bridge

**Files:**
- Modify: `src/crud_views_adminlte/checks.py`
- Test: `tests/crud_views_adminlte/test_navigation.py` (`SidebarCheckTests`)

**Interfaces:**
- Produces: `check_sidebar_navigation(app_configs=None, **kwargs) -> list[CheckMessage]`, registered with
  `Tags.templates`; ids:
  - `crud_views_adminlte.E016`: setting set, `crud_views_experimental` not installed;
  - `crud_views_adminlte.E017`: `get_navigation(name)` raises (name neither in `CRUD_VIEWS_NAVS` nor registered with
    `register_navigation`); message names the setting value;
  - `crud_views_adminlte.E018`: `crud_views_adminlte.context_processors.sidebar_navigation` missing from the
    DjangoTemplates backend's `context_processors`, or listed before `django_adminlte4.context_processors.adminlte`.
  No setting → no message.

- [ ] **Step 1:** Tests: one per id plus `test_no_setting_no_message` and `test_valid_setup_no_message`
  (`override_settings`, call the function directly).
- [ ] **Step 2:** Run; FAIL.
- [ ] **Step 3:** Implement (catch `ImproperlyConfigured`/`ImportError` from `get_navigation` for E017).
- [ ] **Step 4:** Run theme suite; green. ruff; commit `feat(theme): checks E016-E018 for the sidebar navigation`.

### Task 5: Theme docs

**Files:**
- Modify: `docs/menu.md` (new section "Sidebar from experimental navigation"), `docs/installation.md` (a second
  python block starting `# settings.py (optional: experimental navigation)`), `docs/theme_internals.md` (rows for
  the keys, tree CSS A23, bridge A21/A22), `tests/crud_views_adminlte/test_docs.py`, `CLAUDE.md`

- [ ] **Step 1:** `test_docs.py`: `docs_settings()` keeps reading the main block; add `OPTIONAL_APPS =
  {"crud_views_experimental"}` excluded from the "every non-test app is in the docs block" loop, and
  `test_docs_optional_navigation_block` that execs the optional block and asserts it adds `crud_views_experimental`
  after `crud_views`, sets `CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION`, and appends
  `crud_views_adminlte.context_processors.sidebar_navigation` after the host's processor.
- [ ] **Step 2:** Run; FAIL until the docs block exists; write the docs; run green.
- [ ] **Step 3:** `docs/menu.md` content: enabling, the setting, the processor order, conversion table (the rules of
  Task 3), limits (group icons and group URLs not rendered; highlighting by URL path; no `aria-current`; top bar
  stays `ADMINLTE["menu"]`), the checks; the existing `viewset` entries remain the non-experimental way.
- [ ] **Step 4:** `CLAUDE.md`: Architecture gains `context_processors.py` and `checks.py` E016-E018; host-setup
  paragraph notes the optional processor; tracker ID range `A1-A23`, `C1-C11`.
- [ ] **Step 5:** `unset VIRTUAL_ENV; uvx nox -s docs` green; ruff; commit `docs: experimental navigation in the
  theme guide`.

### Task 6: Demo main menu on experimental navigation

**Files:**
- Create: `example/config/navigation.py` (Tabler's `example/config/navigation.py` at `1adca30`)
- Modify: `example/config/settings.py` (INSTALLED_APPS, `CRUD_VIEWS_NAVS = {"main": "config.navigation.main"}`,
  `CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION = "main"`, processor after the host's; `ADMINLTE["menu"]` → `[]` and the
  `config.menu` import removed; `VIEWSET_FILTERS` stay)
- Delete: `example/config/menu.py`
- Modify: `example/dashboard/tests.py` (`NavigationTests` ~l.638, `_used_icons` ~l.912 walks `main.items`
  recursively instead of `MENU`), `example/config/test_pages.py` (`MenuPerRoleTests`)

- [ ] **Step 1:** Port `navigation.py`: Python identical to Tabler's except icon values — use this demo's semantic
  names/`bi:` values matching today's `config/menu.py` (`dashboard`, `showcase`, `theming`, `users`, and the section
  keys `sales`/`catalog`/`roastery`; a Developer/Users group icon is dropped by the bridge but stays declared for
  parity). Docstring's rendering sentence says: rendered by the theme's sidebar processor as one header per section.
- [ ] **Step 2:** Update tests first: `NavigationTests` keeps its header/link expectations (same headers Sales,
  Catalog, Roastery, Developer, Users; same hrefs); add `test_users_section_hidden_without_permission` (A14 workaround
  gone, empty group dropped); `MenuPerRoleTests` unchanged expectations except where the drop of the `can` header
  changes them; keep `test_a_user_without_permissions_still_sees_customers_c7`. `_used_icons` walks the navigation.
- [ ] **Step 3:** Run demo tests; FAIL (no navigation yet) → apply settings + navigation; run; green.
- [ ] **Step 4:** `manage.py check --fail-level WARNING` clean (E016-E018 quiet, upstream `experimental_navigation.*`
  quiet).
- [ ] **Step 5:** ruff; commit `example: main menu on experimental navigation (port of Tabler 1adca30)`.

### Task 7: Demo roastery: nested lot batches, lot NavBar, lot tree

**Files (port from `../django-crud-views-tabler` at `1adca30`; diff against `1adca30^` to see the change):**
- Modify: `example/roastery/forms.py`, `example/roastery/urls.py`, `example/roastery/views.py`,
  `example/config/showcode.py` (`navigation.py` in `APP_FILES`), `example/static/acme/acme.css` (`.acme-tree-stack`)
- Create: `example/roastery/navigation.py`, `example/roastery/templates/roastery/lot_page.html`,
  `example/roastery/templates/roastery/lot_tree_node.html`, `example/static/acme/lot-tree.js`
- Modify: `example/roastery/templates/roastery/session_detail.html`, `example/roastery/tests.py`,
  `example/dashboard/tests.py` (page sweeps reach `lotbatch` views)
- Create: `dev/acme_example_drift.md`

- [ ] **Step 1:** Port Tabler's roastery tests (its `example/roastery/tests.py` diff in `1adca30`) with AdminLTE
  markup in the selectors; extend this repo's page sweeps (`test_every_page_renders`,
  `test_every_viewset_view_is_reached`) to the `lotbatch` URLs. Run; FAIL.
- [ ] **Step 2:** Port the Python files unchanged (this repo's `roastery/views.py` differs from Tabler's pre-#10
  version by 6 lines: keep those, they are theme reasons; check each).
- [ ] **Step 3:** Templates in AdminLTE/Bootstrap markup: `lot_page.html` extends `project/crud_views.html`;
  `row g-3`, tree in a `card` in `col-lg-3` with header "This lot" and a `d-lg-none` collapse toggle
  (`data-bs-toggle="collapse" data-bs-target="#lot-tree"`, icon via `{% cv_icon %}`), content in `col-lg-9`;
  `navigation.css` in `extra_head`/`extra_css` and `tree.js` (defer) in `extra_js`, only on this template.
  `lot-tree.js`: Tabler's script with selector `[data-bs-target="#lot-tree"]`. `lot_tree_node.html` badges:
  `text-bg-secondary`-subtle vocabulary (`bg-secondary-subtle text-secondary-emphasis`, sessions
  `bg-success-subtle text-success-emphasis`, counts `text-body-secondary`). `session_detail.html`: Tabler's
  rearrangement in this repo's card markup.
- [ ] **Step 4:** `uv run python manage.py migrate` (upstream workflow 0003 and any roastery migration Tabler added —
  copy it if present), demo tests green, check clean.
- [ ] **Step 5:** `dev/acme_example_drift.md`: baseline Tabler `1adca30`/`66fb8fa` and upstream `b6dc4f10`; table of
  every `example/` path differing from Tabler (`diff -r` both `example/` trees, excluding `__pycache__`, db, media),
  kind and reason; record the highlighting difference (A22) per page: nested order, nested lot, flat batch,
  users-new. Non-theme Python differences get fixed, not listed. Link it from `dev/README.md`.
- [ ] **Step 6:** ruff; commit `example: nested lot batches, lot NavBar and lot tree (port of Tabler 1adca30)`.

### Task 8: Demo docs, tracker close-out, full verification

**Files:**
- Modify: `docs/demo.md`, `superpowers/notes/upstream-tracker.md`

- [ ] **Step 1:** `docs/demo.md`: the menu comes from `config/navigation.py`; the lot page shows the tree and NavBar.
- [ ] **Step 2:** Tracker sync section completed: navigation adopted (#423, #425, #428, #430), the A10/A14/C7 status
  notes, Tabler finding 45 (Customers for every signed-in user) stated as unchanged C7 behaviour.
- [ ] **Step 3:** `task test` green; `unset VIRTUAL_ENV; uvx nox -s "tests-3.15(django='6.1')"
  "examples-3.15(django='6.1')" "tests-3.12(django='6.0')" "examples-3.12(django='6.0')" package docs` green
  (names per `uvx nox -l`).
- [ ] **Step 4:** Browser pass (`task up`, headless Chromium via Playwright as on 2026-11-23): sidebar as alex, sam,
  kim, light and dark, 1280 and 375px; `/orders/<pk>/` and a nested lot batch page show the expected highlighted
  entry; lot tree and NavBar on a lot page, collapse toggle below lg; customer cards' Details outline readable in
  both modes with sienna (if not: `acme.css` rule under A13, test + tracker); a modal delete, a formset row add/remove
  and a conditional toggle with no console errors. Record the pass in the tracker section.
- [ ] **Step 5:** ruff; commit `docs: tracker and demo for the b6dc4f10 sync`; push and open the PR (body ends with
  the Claude Code line).
