import uuid
from django.conf import settings
from django.db import models
from store.models import Product


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'En attente de paiement'),
        ('paid', 'Payée'),
        ('processing', 'En préparation'),
        ('shipped', 'Expédiée'),
        ('delivered', 'Livrée'),
        ('cancelled', 'Annulée'),
    ]

    PAYMENT_CHOICES = [
        ('cash_on_delivery', 'Paiement à la livraison'),
        ('card', 'Carte bancaire'),
    ]

    order_number = models.UUIDField('Numéro de commande', default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders', verbose_name='Client')

    full_name = models.CharField('Nom complet', max_length=150)
    email = models.EmailField('Email')
    phone_number = models.CharField('Téléphone', max_length=20)
    address = models.CharField('Adresse', max_length=255)
    city = models.CharField('Ville', max_length=100)
    postal_code = models.CharField('Code postal', max_length=20)
    country = models.CharField('Pays', max_length=100, default='Maroc')

    payment_method = models.CharField('Mode de paiement', max_length=20, choices=PAYMENT_CHOICES, default='cash_on_delivery')
    status = models.CharField('Statut', max_length=20, choices=STATUS_CHOICES, default='pending')

    subtotal = models.DecimalField('Sous-total', max_digits=10, decimal_places=2)
    shipping_cost = models.DecimalField('Frais de livraison', max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField('Total', max_digits=10, decimal_places=2)

    created_at = models.DateTimeField('Créée le', auto_now_add=True)
    updated_at = models.DateTimeField('Mise à jour le', auto_now=True)

    class Meta:
        verbose_name = 'Commande'
        verbose_name_plural = 'Commandes'
        ordering = ['-created_at']

    def __str__(self):
        return f"Commande {self.order_number} — {self.user}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField('Nom du produit', max_length=200)
    unit_price = models.DecimalField('Prix unitaire', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('Quantité', default=1)

    class Meta:
        verbose_name = 'Article de commande'
        verbose_name_plural = 'Articles de commande'

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
