from django.urls import path

from . import views

urlpatterns = [
    path("generators/<int:generator_id>/report/", views.generator_report),
]
