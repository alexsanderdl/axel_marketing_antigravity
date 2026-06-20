from django.urls import path
from .views import chat_agent_view

urlpatterns = [
    path('chat/', chat_agent_view, name='ai_chat'),
]
