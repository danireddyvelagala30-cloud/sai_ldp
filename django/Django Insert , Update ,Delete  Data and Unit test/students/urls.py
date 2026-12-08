from django.urls import path

from students import views

app_name = "students"

urlpatterns = [
    path("", views.student_list, name="list"),
    path("create/", views.student_create, name="create"),
    path("<int:pk>/update/", views.student_update, name="update"),
    path("<int:pk>/delete/", views.student_delete, name="delete"),
    path("ui/<int:pk>/delete/", views.student_ui_delete, name="ui_delete"),
]
