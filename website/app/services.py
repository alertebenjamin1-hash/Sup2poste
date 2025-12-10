"""
Services métier pour la logique applicative
Respecte le principe de Separation of Concerns (SoC)
"""

from django.db.models import Count, Q, Sum, Avg
from django.utils import timezone
from .models import Parcel, User, DeliveryHistory, Transaction


class ParcelService:
    """Service pour la gestion des colis"""

    @staticmethod
    def create_parcel(sender, data):
        """Crée un nouveau colis"""
        parcel = Parcel(sender=sender, **data)
        parcel.save()

        # Créer l'historique initial
        DeliveryHistory.objects.create(
            parcel=parcel,
            status=0,
            location=parcel.address_departure,
            notes="Colis enregistré",
            created_by=sender
        )

        return parcel

    @staticmethod
    def update_parcel_status(parcel, new_status, location="", notes="", user=None):
        """Met à jour le statut d'un colis et crée un historique"""
        parcel.status = new_status

        if new_status == 4:  # Livré
            parcel.delivered_at = timezone.now()

        parcel.save()

        # Créer l'historique
        DeliveryHistory.objects.create(
            parcel=parcel,
            status=new_status,
            location=location,
            notes=notes,
            created_by=user
        )

        return parcel

    @staticmethod
    def search_parcels(tracking_number=None, status=None, user=None):
        """Recherche des colis selon différents critères"""
        queryset = Parcel.objects.all()

        if tracking_number:
            queryset = queryset.filter(tracking_number__icontains=tracking_number)

        if status is not None and status != '':
            queryset = queryset.filter(status=status)

        if user:
            if user.is_client:
                queryset = queryset.filter(sender=user)
            elif user.is_deliverer:
                queryset = queryset.filter(deliverer=user)

        return queryset

    @staticmethod
    def get_user_parcels(user):
        """Récupère les colis d'un utilisateur selon son rôle"""
        if user.is_client:
            return Parcel.objects.filter(sender=user)
        elif user.is_deliverer:
            return Parcel.objects.filter(deliverer=user)
        return Parcel.objects.none()

    @staticmethod
    def assign_deliverer(parcel, deliverer):
        """Assigne un livreur à un colis"""
        if not deliverer.is_deliverer:
            raise ValueError("L'utilisateur doit être un livreur")

        parcel.deliverer = deliverer
        parcel.save()

        return parcel


class StatisticsService:
    """Service pour les statistiques"""

    @staticmethod
    def get_dashboard_stats(user=None):
        """Récupère les statistiques pour le tableau de bord"""
        if user and user.is_client:
            parcels = Parcel.objects.filter(sender=user)
        elif user and user.is_deliverer:
            parcels = Parcel.objects.filter(deliverer=user)
        else:
            parcels = Parcel.objects.all()

        total_parcels = parcels.count()
        delivered_parcels = parcels.filter(status=4).count()
        pending_parcels = parcels.filter(status__in=[0, 1, 2, 3]).count()
        problem_parcels = parcels.filter(status=5).count()

        # Statistiques par statut
        status_breakdown = parcels.values('status').annotate(count=Count('id'))

        # Revenus total (si admin)
        total_revenue = 0
        if not user or user.is_staff:
            total_revenue = Parcel.objects.aggregate(Sum('price'))['price__sum'] or 0

        return {
            'total_parcels': total_parcels,
            'delivered_parcels': delivered_parcels,
            'pending_parcels': pending_parcels,
            'problem_parcels': problem_parcels,
            'status_breakdown': list(status_breakdown),
            'total_revenue': total_revenue,
            'delivery_rate': (delivered_parcels / total_parcels * 100) if total_parcels > 0 else 0,
        }

    @staticmethod
    def get_recent_activity(limit=10, user=None):
        """Récupère l'activité récente"""
        if user and user.is_client:
            history = DeliveryHistory.objects.filter(parcel__sender=user)
        elif user and user.is_deliverer:
            history = DeliveryHistory.objects.filter(parcel__deliverer=user)
        else:
            history = DeliveryHistory.objects.all()

        return history.select_related('parcel', 'created_by')[:limit]


class TransactionService:
    """Service pour la gestion des transactions"""

    @staticmethod
    def create_transaction(parcel, payment_method):
        """Crée une transaction pour un colis"""
        transaction = Transaction(
            parcel=parcel,
            amount=parcel.price,
            payment_method=payment_method
        )
        transaction.save()
        return transaction

    @staticmethod
    def complete_transaction(transaction):
        """Finalise une transaction"""
        transaction.status = 'completed'
        transaction.completed_at = timezone.now()
        transaction.save()
        return transaction

    @staticmethod
    def refund_transaction(transaction):
        """Rembourse une transaction"""
        transaction.status = 'refunded'
        transaction.save()
        return transaction


class PricingService:
    """Service pour le calcul des prix"""

    BASE_PRICE = 5.0
    PRICE_PER_KG = 2.0
    DISTANCE_MULTIPLIER = 0.1  # Prix additionnel par km

    @staticmethod
    def calculate_parcel_price(weight, distance_km=0):
        """
        Calcule le prix d'un colis

        Args:
            weight: Poids en kg
            distance_km: Distance en kilomètres (optionnel)

        Returns:
            Prix total en euros
        """
        price = PricingService.BASE_PRICE
        price += float(weight) * PricingService.PRICE_PER_KG

        if distance_km > 0:
            price += distance_km * PricingService.DISTANCE_MULTIPLIER

        return round(price, 2)

    @staticmethod
    def get_price_estimate(weight, distance_km=0):
        """
        Retourne une estimation détaillée du prix

        Returns:
            dict avec breakdown des prix
        """
        base = PricingService.BASE_PRICE
        weight_cost = float(weight) * PricingService.PRICE_PER_KG
        distance_cost = distance_km * PricingService.DISTANCE_MULTIPLIER if distance_km > 0 else 0
        total = base + weight_cost + distance_cost

        return {
            'base_price': base,
            'weight_cost': weight_cost,
            'distance_cost': distance_cost,
            'total': round(total, 2)
        }
