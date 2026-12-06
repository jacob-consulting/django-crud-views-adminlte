from django.contrib.auth import views as auth_views
from django.http import HttpResponse
from django.urls import include, path
from django.views.generic import TemplateView

dashboard_urls = ([path("", lambda request: HttpResponse("dashboard"), name="index")], "dashboard")

urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("tests.crud_views_adminlte.testapp.urls")),
    path("dashboard/", include(dashboard_urls)),
    # A plain host page, open to anonymous users: the sidebar bridge tests render the sidebar through it.
    path("shell/", TemplateView.as_view(template_name="adminlte/page.html"), name="shell"),
]
