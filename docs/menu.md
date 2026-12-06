# Menu

adminlte-django builds the sidebar from `ADMINLTE["menu"]`. The theme adds entries that point at a ViewSet:

```python
ADMINLTE = {
    "menu": [
        {"text": "Dashboard", "route": "dashboard:index", "icon": "bi bi-speedometer2"},
        {"header": "Catalog"},
        {"viewset": "product", "text": "Products"},
        {"viewset": "product", "view": "create", "text": "New product", "icon": "bi bi-plus-lg"},
    ],
    "filters": [*VIEWSET_FILTERS, *DEFAULT_FILTERS],
}
```

| Key | Meaning |
|---|---|
| `viewset` | The `name=` of the ViewSet. Required. |
| `text` | The label. Required (tracker C3: crud_views has no request-free label for a ViewSet). |
| `view` | The view key, default `"list"`. A ViewSet with only a card view works with `"list"`. |
| `icon` | CSS classes of the icon. Default: the ViewSet's `icon_header`, resolved to its classes (tracker C4); a library whose icons are not font classes needs its own `icon`. |

Entries work inside `submenu` too. The other keys (`route`, `url`, `can`, `header`) stay the host's.

## Who sees an entry

The link is shown to a signed-in user for whom the view class's `cv_has_access(user)` is true: the model-level
permission check crud_views itself uses for links without an object.

- **Anonymous users see no ViewSet entry**, including on the sign-in, 403 and 404 pages that render the menu.
- `cv_has_access` answers the permission question only. A view guarded by `LoginRequiredMixin`, a `test_func` or a custom
  `dispatch` is not seen as guarded: the link shows, and the click ends in a redirect or a 403 (tracker C6).
- For Guardian ViewSets, object-level grants cannot be seen without an object, so a list shows to any user who may
  pass the global check, and opens an empty list for a user without grants (tracker C7). The demo's Customers entry is
  an example.
- A submenu parent whose children the ViewSet gate hid (no access to the ViewSet) is dropped, unless it links
  somewhere itself (tracker A10). A parent emptied by a host `can` check, or whose entries are all misconfigured,
  stays as a dead `#` link (the host's behaviour). A menu
  `header` stays when everything under it is hidden (tracker A14).

## Sidebar from experimental navigation

The `viewset` entries above are the non-experimental way and need nothing but the filters. If you use django-crud-views'
experimental navigation (`crud_views_experimental`, a named `Navigation` with groups, links and its own access rules),
the theme can show it as the whole sidebar.

1. Add `crud_views_experimental` to `INSTALLED_APPS` and define the navigation (`CRUD_VIEWS_NAVS` or
   `register_navigation`).
2. Set `CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION = "<navigation name>"`.
3. List `crud_views_adminlte.context_processors.sidebar_navigation` in the template `context_processors` **after**
   `django_adminlte4.context_processors.adminlte`: it replaces the host's `adminlte_menu_sidebar`, built lazily per
   request. See [Installation](installation.md#optional-experimental-navigation) for the block.

Without the setting the processor does nothing. With it on, the navigation owns the whole sidebar: `ADMINLTE["menu"]`
no longer feeds it, but it still feeds the top bar (tracker A21).

| Navigation node | Sidebar |
|---|---|
| Top-level group | a `header` followed by its children; the group's own URL is not rendered |
| Group below the top level | a collapsible treeview; the group's own URL is not rendered |
| Link or ViewSet node | an entry with its label, URL and icon |
| Node the user may not open, group left empty | left out (no header without entries) |

- Labels are plain text; the host template escapes them.
- An icon without a library prefix is used as a raw CSS class. Only a value with no class form (an unknown library
  prefix, or a non-font renderer such as an SVG sprite) gets the host's fallback icon.
- A request without a `user` gets an empty sidebar, and so does a user who may open nothing.
- No `aria-current="page"` is rendered on the current entry (tracker A21).

### Highlighting

Upstream marks the exact page. Everything else is the host's `ActiveFilter` URL-prefix rule (path segments, so `/order/`
does not match `/orders/`): a detail or edit page lights its list's entry, and a create page such as `/author/create/`
lights both the list entry and the create entry when both are in the navigation. Highlighting follows the URL path, not
the ViewSet ancestry: a child ViewSet's page lights the parent's entry only if its URL is nested under it. The Tabler
and CoreUI themes mark by ancestry (tracker A22).

### Tree styling

The `experimental-navigation-*` class keys are registered when `crud_views_experimental` is installed. The theme sets
tighter row density, the nested indent and a hover background for the navigation's own `tree.html` template
(tracker A23); see [Theme internals](theme_internals.md#overrides-and-workarounds).

## Ordering rule

The host runs every filter that does not depend on the request once per process, before any per-request filter,
whatever the order of `ADMINLTE["filters"]` (tracker A2). The theme therefore has two filters:

- `ViewSetHrefFilter` (once per process): resolves the URL and the icon, and must come before the host's `HrefFilter`,
  which would otherwise set `href="#"`.
- `ViewSetGateFilter` (per request): checks access.

`VIEWSET_FILTERS` lists both; put it in front of `DEFAULT_FILTERS`.

## System checks

```shell
python manage.py check
```

| Id | Meaning |
|---|---|
| `crud_views_adminlte.E010` | The entry names a ViewSet that is not registered (ViewSets register when the URLconf is imported, tracker C5; the check imports it). |
| `crud_views_adminlte.E011` | The ViewSet is a child: its URLs need the parent's primary key and cannot be reversed globally. Link the parent instead. |
| `crud_views_adminlte.E012` | The ViewSet has no view with that key. |
| `crud_views_adminlte.E013` | `ADMINLTE["filters"]` lacks `ViewSetHrefFilter` before `HrefFilter`, or `ViewSetGateFilter`. |
| `crud_views_adminlte.E014` | The entry has no `text`. |
| `crud_views_adminlte.E015` | The view is an object view (detail, update, delete): its URL needs a primary key. Use a view without an object, such as `list` or `create`. |
| `crud_views_adminlte.E016` | `CRUD_VIEWS_ADMINLTE_SIDEBAR_NAVIGATION` is set but `crud_views_experimental` is not installed. |
| `crud_views_adminlte.E017` | The setting does not name a navigation (`CRUD_VIEWS_NAVS` key or `register_navigation` name). |
| `crud_views_adminlte.E018` | `sidebar_navigation` is not a template context processor after the host's `adminlte` one. |
| `crud_views_adminlte.E019` | The navigation has an owner (`Navigation(viewset=...)`): a context processor has no view or root to resolve it from. |

Misconfiguration is an error at startup rather than a `NoReverseMatch` on every page. At runtime an unusable entry is left
out of the menu.
