# your_app/routing.py
from django.urls import re_path
from Women_Safety_Analytics import consumers

websocket_urlpatterns = [
    re_path(r'ws/video_feed/$', consumers.VideoFeedConsumer.as_asgi()),
]
