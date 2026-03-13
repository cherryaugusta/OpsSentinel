from __future__ import annotations

import json
from channels.generic.websocket import AsyncWebsocketConsumer


class LiveEventsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("live_events", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("live_events", self.channel_name)

    async def live_event(self, event):
        await self.send(text_data=json.dumps(event["payload"]))


class LiveIncidentsConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("live_incidents", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("live_incidents", self.channel_name)

    async def live_incident(self, event):
        await self.send(text_data=json.dumps(event["payload"]))
