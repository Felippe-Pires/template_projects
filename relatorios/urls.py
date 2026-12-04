from django.urls import path

from . import views

app_name = "relatorios"

urlpatterns = [
    path("saude/", views.saude, name="saude"),
    path("saude/csv/", views.saude_csv, name="saude_csv"),
]