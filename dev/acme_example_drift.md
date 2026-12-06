# Acme example: what differs from the Tabler theme's copy, and why

The Acme Roasters demo (`example/`) is kept the same in every theme repo, so that a difference between two demos shows
the theme, not the app. This file lists every path under `example/` that differs from django-crud-views-tabler's copy,
with the reason. A Python difference without a theme reason is a bug to fix, not a line to add here.

Compared on 2026-12-06: Tabler `main` @ `66fb8fa` (its PR #14; the experimental navigation port is its PR #10,
`1adca30`; #14 only renamed the ordered view in `catalog/views.py`) against this repo's
`feat/upstream-b6dc4f10-navigation` after the lot tree port, with django-crud-views `main` @ `b6dc4f10`.

To regenerate:

```shell
diff -rq ../django-crud-views-tabler/example example -x __pycache__ -x db.sqlite3 -x media -x .pytest_cache
python3 ../django-crud-views/superpowers/prompts/acme-example-sync/drift.py report   # all theme repos
```

## Identical to Tabler

Every other file under `example/`. From the experimental navigation port in particular: `roastery/forms.py`,
`roastery/urls.py`, `roastery/navigation.py`, `roastery/tests.py`, `static/acme/lot-tree.js` (Tabler's script already
targets Bootstrap's `[data-bs-target="#lot-tree"]`), `config/templatetags/` (`acme_nav.py` deleted in both).

## Different, and why

Kinds: **markup** (the theme's own classes, components and data attributes), **vocabulary** (the same meaning in the
theme's colour and icon names; Tabler's palette `green`/`azure`/`orange`/`purple`/... is Bootstrap's theme colours
`success`/`info`/`warning`/`primary`/..., Tabler's `bg-<c>-lt` badge is `bg-<c>-subtle text-<c>-emphasis`), **wiring**
(theme package names, paths, URLs, the host shell adminlte-django), **deploy** (Tabler's public demo on Render),
**tests** (assertions about the theme's markup, AdminLTE-only guards), **pending** (upstream drift Tabler has not
caught up with yet).

### Upstream `b6dc4f10` (2026-12-06): not yet in Tabler

Drift to close, not a deliberate difference. This repo's demo takes `ListViewFilterFormHelper` and
`cv_is_modal_request` from their package-level paths (`crud_views.lib.views`, `crud_views.lib.view`; upstream #438,
#442, stable public imports #457). Tabler's demo still imports them from `crud_views.lib.views.list` and
`crud_views.lib.view.base`. Once Tabler follows, these rows go away.

| Path | Kind | What differs |
|---|---|---|
| `catalog/views.py`, `sales/views/orders.py`, `sales/views/subscriptions.py`, `sales/views/customers.py`, `showcase/views.py` | pending | `ListViewFilterFormHelper` from `crud_views.lib.views` |
| `roastery/views.py` | pending | `ListViewFilterFormHelper` from `crud_views.lib.views`, `cv_is_modal_request` from `crud_views.lib.view` (Tabler: `crud_views.lib.view.base`) |

### Experimental navigation port (Tabler `1adca30`, here 2026-12-06)

| Path | Kind | What differs |
|---|---|---|
| `config/navigation.py` | vocabulary, wiring | the five library-qualified icons (`tabler:dashboard`, `code`, `layout-grid`, `palette`, `users`) are the semantic names `dashboard`, `code`, `showcase`, `theming`, `users`; the docstring describes the theme's sidebar processor (no top bar) |
| `config/settings.py` | wiring | the same navigation changes as Tabler (`crud_views_experimental`, `CRUD_VIEWS_NAVS`, `acme_nav` gone) plus the sidebar processor; older: adminlte-django's host setup (`django_components`, loaders, `COMPONENTS`, `STATICFILES_FINDERS`, `ADMINLTE`), the theme apps, crispy-bootstrap5, `CRUD_VIEWS_ICONS` from `bi:` names, `CRUD_VIEWS_BREADCRUMB_PREFIX`, `DJANGO_TABLES2_TEMPLATE`, `SILENCED_SYSTEM_CHECKS`; deploy: Tabler's `ALLOWED_HOSTS` demo host and `CSRF_TRUSTED_ORIGINS` |
| `config/showcode.py` | wiring | the same `APP_FILES` change; older: theme package paths, the host shell named with its installed version (`host_package`) instead of a line count of `src/django_tabler`, the extra host settings in `THEME_SETTINGS` |
| `config/icons.py` | vocabulary | Bootstrap Icons names for every key; `icon_class` for markup that takes a class; one extra key `expand` (`chevron-double-down`) for the lot tree card's toggle, where Tabler's template names the Tabler icon `chevrons-down` directly |
| `roastery/views.py` | vocabulary | `score_badge`: `success`/`info`/`warning` subtle badge (Tabler: `green`/`lime`/`orange` `-lt`); the imports under "pending" above; every navigation change is byte-identical |
| `roastery/templates/roastery/lot_page.html` | markup | same structure; extends the same `project/crud_views.html`; `navigation.css` in `extra_css` (Tabler: `extra_head`, a block the theme page does not have); Bootstrap card header (`d-flex`, `h6`) with a `btn-link link-secondary` toggle (Tabler: `card-actions`, `btn-ghost-secondary btn-icon`); `{% cv_icon "expand" %}` (Tabler: `{% icon "chevrons-down" %}`) |
| `roastery/templates/roastery/lot_tree_node.html` | markup | same structure; `bg-secondary-subtle text-secondary-emphasis` / `bg-success-subtle text-success-emphasis` badges (Tabler: `bg-secondary-lt` / `bg-green-lt`), `text-body-secondary` (Tabler: `text-secondary`) |
| `roastery/templates/roastery/session_detail.html` | markup | the same rearrangement (session facts first, both cards full width); a `dl` with three `col-sm-4` items where Tabler has a datagrid, `h6` card headings, `row g-4` (Tabler: `row-cards`) |
| `static/acme/acme.css` | markup | `.acme-tree-stack` identical; older: AdminLTE-specific rules (initials avatar, code panel) where Tabler has its own |
| `dashboard/tests.py` | tests | the same `test_code_panel_shows_the_lot_tree_declaration`; the page sweep (`AdminltePagesTests`) additionally asserts the four `lotbatch` views are reached; `test_every_icon_named_in_templates_is_semantic` guards the new `expand` key; older: AdminLTE markup assertions and the navigation tests written against the theme's sidebar (per-role menus: `config/test_pages.py` `MenuPerRoleTests`) |

### Older differences (before the navigation port)

| Path | Kind | What differs |
|---|---|---|
| `catalog/models.py`, `catalog/seed.py`, `showcase/models.py`, `sales/models.py` (`AVATAR_COLORS`) | vocabulary | Bootstrap theme colour names and help texts instead of Tabler's palette |
| `catalog/migrations/0003_flavornote_color_help_text.py`, `0004_flavornote_color_help_text_bootstrap.py` | vocabulary | this repo only: the colour field's help text names Bootstrap colours |
| `sales/models.py` (`steps`) | markup | each step also carries `done`: Bootstrap has no steps component, so `order_steps.html` colours the steps before the current one itself; Tabler's `steps` component does that in CSS |
| `sales/views/addresses.py`, `sales/views/customers.py`, `sales/views/subscriptions.py`, `shipping/views.py`, `showcase/views.py` (stock badge) | vocabulary, markup | subtle badges; `acme-avatar` instead of Tabler's `avatar avatar-sm` |
| `sales/forms.py` | markup | the "Delivery" heading is not a `.card-title` (AdminLTE floats it, tracker A17) |
| `sales/views/order_bulk.py` | wiring | the comment names tracker C11 |
| `showcase/views.py` | markup | crispy-bootstrap5's `FloatingField`/`Switch` and a disabled `Field` instead of django_tabler's `UneditableField`; `form-range`/`form-control-color` set on the widgets |
| `showcase/management/commands/seed_demo_showcase.py` | wiring | help text without "Tabler" |
| `config/views.py` | wiring | theme package names, doc URL, the host package instead of the shell's file list |
| `dashboard/views.py` | markup | preformatted titles for adminlte-django's info boxes |
| `dashboard/templatetags/` | markup | this repo only: initials and icon-class filters for the host pages |
| `dashboard/static/dashboard/revenue-chart.js` | markup | Bootstrap CSS variables instead of `--tblr-*` |
| `dashboard/templates/dashboard/*.html`, `catalog/templates/catalog/product_card.html`, `sales/templates/sales/**`, `shipping/templates/shipping/shipment_detail.html`, `showcase/templates/showcase/showcaseitem_detail.html`, `templates/project/{code_panel,code_panel_shell,crud_views,theming}.html`, `templates/registration/login.html` | markup | AdminLTE / Bootstrap 5.3 markup for the same content |
| `templates/project/_head.html`, `templates/project/page.html` | wiring | this repo only: the Acme head and the page for host (non-crud) pages on adminlte-django |
| `static/acme/code-panel.js`, `static/acme/favicon.svg` | markup | comments name Bootstrap; explicit favicon size |
| `catalog/tests.py`, `shipping/tests.py`, `showcase/tests.py`, `sales/tests/*.py`, `config/test_pages.py`, `sales/tests/markup.py` | tests | assertions on AdminLTE markup; `config/test_pages.py` and `sales/tests/markup.py` exist only here |
| Tabler only: `config/{boot,ratelimit,settings_demo,urls_demo,test_boot,test_demo,test_ratelimit}.py`, `templates/project/429.html` | deploy | Tabler's public demo |
| Tabler only: `templates/django_tabler/`, `dashboard/static/dashboard/app.css` | markup | Tabler's shell override and an ApexCharts fix for Tabler's `oklch()` colours |

## Sidebar highlighting (tracker A22)

Tabler passes the view to the navigation, so its sidebar marks an entry by ViewSet ancestry. This theme's sidebar
processor has only the request and marks entries by URL path prefix (host `ActiveFilter`). Measured as `alex` on the
seeded demo, 2026-12-06:

| Page | Example URL | Tabler marks | This theme marks |
|---|---|---|---|
| nested order | `/customer/19/order/72/detail/` | Customers | Customers (`/customer/`), same |
| nested lot (session, nested batch list and detail) | `/lot/2/lotbatch/30/detail/` | Green lots | Green lots (`/lot/`), same |
| flat batch (detail, update) | `/batch/30/detail/` | Roast batches | Roast batches (`/batch/`), same |
| users-new (invalid POST re-renders the user list) | `/users/new/` | nothing (`test_users_create_page_does_not_mark_users`) | Users (`/users/`): the URL is under `/users/`; accepted (A22) |
