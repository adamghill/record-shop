from django.urls import path

from . import views

urlpatterns = [
    path("", views.record_list, name="record_list"),
    path("records.json", views.record_json, name="record_json"),
    path("records/<int:pk>/", views.record_detail, name="record_detail"),
]
