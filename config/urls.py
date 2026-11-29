"""Separa a administração das páginas públicas da loja."""
from django.contrib import admin
from django.urls import include, path
urlpatterns = [path("admin/", admin.site.urls), path("", include("loja.urls"))]
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "recuperar-senha/",
        auth_views.PasswordResetView.as_view(
            template_name="loja/password_reset_form.html",
            email_template_name="loja/password_reset_email.html",
            html_email_template_name="loja/password_reset_html_email.html",
            subject_template_name="loja/password_reset_subject.txt",
        ),
        name="password_reset",
    ),
    path(
        "recuperar-senha/enviado/",
        auth_views.PasswordResetDoneView.as_view(template_name="loja/password_reset_done.html"),
        name="password_reset_done",
    ),
    path(
        "recuperar-senha/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(template_name="loja/password_reset_confirm.html"),
        name="password_reset_confirm",
    ),
    path(
        "recuperar-senha/concluido/",
        auth_views.PasswordResetCompleteView.as_view(template_name="loja/password_reset_complete.html"),
        name="password_reset_complete",
    ),
    path("", include("loja.urls")),
]