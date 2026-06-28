from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TaskViewSet, broadcast, system_health

router = DefaultRouter()
router.register(r'tasks', TaskViewSet)

urlpatterns = [
    path("broadcast/", broadcast, name="broadcast"),
    path("system-health/", system_health, name="system_health"),
    path("", include(router.urls)),
]
