"""
Service d'intégration du chatbot SportFlex avec LiteLLM / Ollama.

LiteLLM fournit une interface unifiée compatible avec l'API OpenAI, qui peut
router les requêtes vers un modèle Ollama exécuté localement (ex: llama3,
mistral, phi3...). Cela permet de changer facilement de fournisseur de LLM
(local via Ollama, ou cloud via une autre clé API) sans modifier le code
métier de l'application.
"""
import logging
from django.conf import settings
from store.models import Product

logger = logging.getLogger(__name__)

try:
    import litellm
except ImportError:  # pragma: no cover
    litellm = None


def build_product_context(user_message, limit=5):
    """Recherche des produits pertinents pour enrichir le contexte du chatbot (RAG simple)."""
    keywords = [w for w in user_message.split() if len(w) > 3]
    if not keywords:
        return ""

    query = Product.objects.filter(is_active=True)
    matched = query.none()
    for kw in keywords:
        matched = matched | query.filter(name__icontains=kw)
        matched = matched | query.filter(description__icontains=kw)
        matched = matched | query.filter(category__name__icontains=kw)

    matched = matched.distinct()[:limit]
    if not matched:
        return ""

    lines = ["Voici quelques produits SportFlex potentiellement pertinents :"]
    for p in matched:
        lines.append(
            f"- {p.name} ({p.category.name}) : {p.current_price} MAD, "
            f"stock {'disponible' if p.in_stock else 'épuisé'}. {p.short_description}"
        )
    return "\n".join(lines)


def get_chatbot_reply(conversation_history, user_message):
    """
    Envoie la conversation au modèle via LiteLLM (backend Ollama) et retourne
    la réponse texte de l'assistant.

    `conversation_history` : liste de dicts {'role': ..., 'content': ...}
    """
    if litellm is None:
        return (
            "Le module litellm n'est pas installé. "
            "Exécutez `pip install litellm` pour activer le chatbot."
        )

    product_context = build_product_context(user_message)

    system_prompt = settings.CHATBOT_SYSTEM_PROMPT
    if product_context:
        system_prompt += "\n\n" + product_context

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_message})

    try:
        response = litellm.completion(
            model=settings.OLLAMA_MODEL,          # ex: "ollama/llama3"
            api_base=settings.OLLAMA_BASE_URL,     # ex: "http://localhost:11434"
            messages=messages,
            temperature=0.4,
            max_tokens=500,
        )
        return response["choices"][0]["message"]["content"].strip()
    except Exception as exc:  # pragma: no cover
        logger.exception("Erreur lors de l'appel au chatbot LiteLLM/Ollama")
        return (
            "Désolé, l'assistant est momentanément indisponible. "
            "Vérifiez qu'Ollama est bien démarré (`ollama serve`) "
            f"et que le modèle '{settings.OLLAMA_MODEL}' est installé."
        )
