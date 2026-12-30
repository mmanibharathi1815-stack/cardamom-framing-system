from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("health/", views.health, name="health"),
] + [
    path(module["path"], views.module_placeholder, {"key": key}, name=key)
    for key, module in views.MODULES.items()
]
