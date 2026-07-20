from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('envoyer/', views.send_message, name='send_message'),
    path('historique/', views.conversation_history, name='conversation_history'),
]
