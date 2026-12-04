from django.urls import path

from . import views

app_name = "practice"

urlpatterns = [
    path("", views.home, name="home"),
    path("hello/", views.hello, name="hello"),
    path("about/", views.about, name="about"),
    path("greet/<str:name>/", views.greet, name="greet"),
    path("user/<int:user_id>/", views.user_detail, name="user-detail"),
    path("search/", views.search, name="search"),
    path("json/", views.json_data, name="json"),
    path("go-home/", views.go_home, name="go-home"),
    path("cbv/", views.SimpleCBV.as_view(), name="cbv"),
]
