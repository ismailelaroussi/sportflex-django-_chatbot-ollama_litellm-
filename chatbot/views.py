import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import ChatConversation, ChatMessage
from .services import get_chatbot_reply


def _get_or_create_conversation(request):
    if request.user.is_authenticated:
        conversation, _ = ChatConversation.objects.get_or_create(
            user=request.user, defaults={}
        )
        return conversation

    if not request.session.session_key:
        request.session.create()
    session_key = request.session.session_key
    conversation, _ = ChatConversation.objects.get_or_create(session_key=session_key)
    return conversation


@require_POST
def send_message(request):
    """Endpoint AJAX appelé par le widget de chat pour envoyer un message utilisateur."""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse({'error': 'Requête invalide.'}, status=400)

    if not user_message:
        return JsonResponse({'error': 'Message vide.'}, status=400)

    conversation = _get_or_create_conversation(request)
    ChatMessage.objects.create(conversation=conversation, role='user', content=user_message)

    history = [
        {'role': m.role, 'content': m.content}
        for m in conversation.messages.exclude(role='system').order_by('created_at')[:20]
    ]

    reply = get_chatbot_reply(history, user_message)
    ChatMessage.objects.create(conversation=conversation, role='assistant', content=reply)

    return JsonResponse({'reply': reply})


def conversation_history(request):
    """Renvoie l'historique de la conversation en cours (pour réafficher le widget)."""
    conversation = _get_or_create_conversation(request)
    messages = [
        {'role': m.role, 'content': m.content}
        for m in conversation.messages.order_by('created_at')
    ]
    return JsonResponse({'messages': messages})
