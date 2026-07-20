from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from store.cart import merge_session_cart_into_user


@receiver(user_logged_in)
def merge_cart_on_login(sender, request, user, **kwargs):
    """Fusionne le panier de session (invité) avec le panier de l'utilisateur qui vient de se connecter."""
    merge_session_cart_into_user(request, user)
