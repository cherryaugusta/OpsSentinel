from django.urls import path, include
from rest_framework.routers import DefaultRouter
from incidents.views import LogEventViewSet, IncidentViewSet

router = DefaultRouter()
router.register(r"events", LogEventViewSet, basename="events")
router.register(r"incidents", IncidentViewSet, basename="incidents")

urlpatterns = [
    path("", include(router.urls)),
]
