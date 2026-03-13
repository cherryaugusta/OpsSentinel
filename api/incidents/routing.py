from django.urls import path
from incidents.consumers import LiveEventsConsumer, LiveIncidentsConsumer

websocket_urlpatterns = [
    path("ws/live/events/", LiveEventsConsumer.as_asgi()),
    path("ws/live/incidents/", LiveIncidentsConsumer.as_asgi()),
]
