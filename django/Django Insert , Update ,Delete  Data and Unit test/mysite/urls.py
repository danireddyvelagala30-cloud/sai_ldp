from django.contrib import admin
from django.urls import include, path

from students.views import student_dashboard

urlpatterns = [
    path("", student_dashboard, name="home"),
    path("admin/", admin.site.urls),
    path("students/", include("students.urls")),
]
