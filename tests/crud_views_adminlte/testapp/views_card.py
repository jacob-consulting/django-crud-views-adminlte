"""A card list of authors with a Details lead action, on its own ViewSet (card button classes, upstream #466)."""

from crud_views.lib.view import CardAction
from crud_views.lib.views import CardListViewPermissionRequired, DetailViewPermissionRequired
from crud_views.lib.viewset import ViewSet

from .models import Author

cv_card_author = ViewSet(model=Author, name="card_author", prefix="card-author", icon_header="bi:person-badge")


class CardAuthorListView(CardListViewPermissionRequired):
    cv_viewset = cv_card_author
    cv_path = ""
    cv_card_actions = [CardAction(key="detail", label="Details", variant="primary")]


class CardAuthorDetailView(DetailViewPermissionRequired):
    cv_viewset = cv_card_author
