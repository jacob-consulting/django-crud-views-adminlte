"""Experimental navigations for the sidebar bridge tests (``CRUD_VIEWS_NAVS`` points here through override_settings)."""

from crud_views_experimental.navigation import Navigation, NavNode

# Library (header) > Authors (link), More (treeview) > New author (link); Card authors (top-level link).
main = Navigation(
    items=[
        NavNode(
            id="library",
            label="Library",
            icon="bi:book",
            children=[
                NavNode(id="authors", label="Authors", viewset="author", key="list"),
                NavNode(
                    id="more",
                    label="More",
                    icon="bi:three-dots",
                    children=[NavNode(id="new-author", label="New author", viewset="author", key="create")],
                ),
            ],
        ),
        NavNode(id="card-authors", label="Card authors", viewset="card_author", key="list"),
    ]
)

# A literal URL whose path is a string prefix, not a path-segment prefix, of the author pages.
prefix = Navigation(
    items=[
        NavNode(id="auth", label="Auth", url="/auth/"),
        NavNode(id="authors", label="Authors", viewset="author", key="list"),
    ]
)

escaped = Navigation(
    items=[NavNode(id="group", label="A & <b>", children=[NavNode(id="link", label="A & <b>", url="/escaped/")])]
)

icons = Navigation(
    items=[
        NavNode(id="authors", label="Authors", viewset="author", key="list"),  # the ViewSet's icon_header
        NavNode(id="star", label="Star", url="/star/", icon="bi:star"),
        NavNode(id="unknown", label="Unknown", url="/unknown/", icon="no-such-library:icon"),
    ]
)

# An owned navigation: a context processor has no view or root to resolve the owner from (check E019).
owned = Navigation(viewset="author", items=[NavNode(id="authors", label="Authors", url="/authors/")])
