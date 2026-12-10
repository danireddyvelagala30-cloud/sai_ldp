"""
Root URL Configuration.

Demonstrates:
- Mounting the Django admin site
- Delegating routes to an app's urls.py via include()
- Mounting extra routes with kwargs passed to a view
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("practice_app.urls")),
]
