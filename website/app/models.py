from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import random
import string


class User(AbstractUser):
    """Utilisateur personnalisé - Client ou Livreur"""
    USER_TYPE_CHOICES = (
        ('client', 'Client'),
        ('deliverer', 'Livreur'),
        ('admin', 'Administrateur'),
    )

    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='client')
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    @property
    def is_client(self):
        return self.user_type == 'client'

    @property
    def is_deliverer(self):
        return self.user_type == 'deliverer'


class ParcelManager(models.Manager):
    """Manager personnalisé pour les colis"""

    def pending(self):
        """Retourne les colis en attente"""
        return self.filter(status__in=[0, 1, 2, 3])

    def delivered(self):
        """Retourne les colis livrés"""
        return self.filter(status=4)

    def with_issues(self):
        """Retourne les colis avec problèmes"""
        return self.filter(status=5)


class Parcel(models.Model):
    """
    Modèle Colis avec gestion complète

    Statuts:
    0 : colis enregistré
    1 : colis envoyé
    2 : colis en transit
    3 : en cours de livraison
    4 : colis livré
    5 : problème de livraison
    """

    STATUS_CHOICES = (
        (0, 'Enregistré'),
        (1, 'Envoyé'),
        (2, 'En transit'),
        (3, 'En cours de livraison'),
        (4, 'Livré'),
        (5, 'Problème de livraison'),
    )

    tracking_number = models.CharField(max_length=16, unique=True, editable=False)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_parcels')
    recipient_name = models.CharField(max_length=200)
    recipient_phone = models.CharField(max_length=20)

    address_departure = models.CharField(max_length=200, verbose_name="Adresse de départ")
    address_arrival = models.CharField(max_length=200, verbose_name="Adresse d'arrivée")

    weight = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0.1)])
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    status = models.IntegerField(choices=STATUS_CHOICES, default=0)
    deliverer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='deliveries')

    description = models.TextField(blank=True, verbose_name="Description du contenu")
    notes = models.TextField(blank=True, verbose_name="Notes")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    objects = ParcelManager()

    class Meta:
        verbose_name = 'Colis'
        verbose_name_plural = 'Colis'
        ordering = ['-created_at']

    def __str__(self):
        return f"Colis n°{self.tracking_number}"

    def save(self, *args, **kwargs):
        if not self.tracking_number:
            self.tracking_number = self.generate_tracking_number()
        if not self.price:
            self.price = self.calculate_price()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_tracking_number():
        """Génère un numéro de suivi unique"""
        prefix = "SP"  # Sup2Poste
        random_part = ''.join(random.choices(string.digits, k=12))
        return f"{prefix}{random_part}"

    def calculate_price(self):
        """Calcule le prix basé sur le poids et la distance estimée"""
        # Prix de base: 5€
        base_price = 5.0

        # Prix par kg: 2€/kg
        weight_price = float(self.weight) * 2.0

        # Prix total
        total = base_price + weight_price

        return round(total, 2)

    @property
    def status_display(self):
        return self.get_status_display()

    @property
    def is_delivered(self):
        return self.status == 4

    @property
    def is_pending(self):
        return self.status in [0, 1, 2, 3]

    def mark_as_delivered(self):
        """Marque le colis comme livré"""
        self.status = 4
        self.delivered_at = timezone.now()
        self.save()


class DeliveryHistory(models.Model):
    """Historique des changements de statut d'un colis"""

    parcel = models.ForeignKey(Parcel, on_delete=models.CASCADE, related_name='history')
    status = models.IntegerField(choices=Parcel.STATUS_CHOICES)
    location = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = 'Historique de livraison'
        verbose_name_plural = 'Historiques de livraison'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.parcel.tracking_number} - {self.get_status_display()}"


class Transaction(models.Model):
    """Modèle de transaction pour le paiement des colis"""

    PAYMENT_METHODS = (
        ('card', 'Carte bancaire'),
        ('cash', 'Espèces'),
        ('paypal', 'PayPal'),
    )

    STATUS_CHOICES = (
        ('pending', 'En attente'),
        ('completed', 'Complétée'),
        ('failed', 'Échouée'),
        ('refunded', 'Remboursée'),
    )

    parcel = models.OneToOneField(Parcel, on_delete=models.CASCADE, related_name='transaction')
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    transaction_id = models.CharField(max_length=100, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Transaction'
        verbose_name_plural = 'Transactions'
        ordering = ['-created_at']

    def __str__(self):
        return f"Transaction {self.transaction_id} - {self.amount}€"

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_transaction_id():
        """Génère un ID de transaction unique"""
        prefix = "TXN"
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        return f"{prefix}{random_part}"

