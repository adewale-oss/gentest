from django.urls import include, path

urlpatterns = [path("fuel/", include("fuel.urls"))]
