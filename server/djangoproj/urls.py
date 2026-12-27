"""URL configuration for the Cars Dealership Django project."""

from pathlib import Path

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView

BASE_DIR = Path(__file__).resolve().parent.parent


def react_app(request, **kwargs):
    """Serve the compiled React single-page application shell."""
    index_file = BASE_DIR / "frontend" / "build" / "index.html"
    if not index_file.exists():
        return HttpResponse(
            "React frontend is not built yet. Run 'npm install && npm run build' "
            "in server/frontend.",
            status=503,
            content_type="text/plain",
        )
    return HttpResponse(
        index_file.read_text(encoding="utf-8"), content_type="text/html"
    )


def health(request):
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("djangoapp/", include("djangoapp.urls")),
    path("favicon.ico", RedirectView.as_view(url="/static/favicon.ico")),
    path("", TemplateView.as_view(template_name="Home.html"), name="home"),
    path("about", TemplateView.as_view(template_name="About.html"), name="about"),
    path("contact", TemplateView.as_view(template_name="Contact.html"), name="contact"),
    path("dealers/<str:state>", react_app, name="dealers_by_state_page"),
    path("dealers", react_app, name="dealers_page"),
    path("dealer/<int:dealer_id>", react_app, name="dealer_page"),
    path("postreview/<int:dealer_id>", react_app, name="post_review_page"),
    path("login", react_app, name="login_page"),
    path("register", react_app, name="register_page"),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
