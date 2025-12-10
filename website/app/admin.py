from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Parcel, DeliveryHistory, Transaction


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Administration des utilisateurs"""
    list_display = ['username', 'email', 'user_type', 'phone', 'created_at']
    list_filter = ['user_type', 'is_staff', 'is_active']
    search_fields = ['username', 'email', 'phone']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('user_type', 'phone', 'address')
        }),
    )


class DeliveryHistoryInline(admin.TabularInline):
    """Historique inline pour les colis"""
    model = DeliveryHistory
    extra = 0
    readonly_fields = ['created_at']


class TransactionInline(admin.StackedInline):
    """Transaction inline pour les colis"""
    model = Transaction
    extra = 0
    readonly_fields = ['transaction_id', 'created_at']


@admin.register(Parcel)
class ParcelAdmin(admin.ModelAdmin):
    """Administration des colis"""
    list_display = [
        'tracking_number', 'sender', 'recipient_name',
        'status', 'weight', 'price', 'created_at'
    ]
    list_filter = ['status', 'created_at', 'delivered_at']
    search_fields = ['tracking_number', 'recipient_name', 'sender__username']
    readonly_fields = ['tracking_number', 'price', 'created_at', 'updated_at']

    fieldsets = (
        ('Informations de suivi', {
            'fields': ('tracking_number', 'status', 'sender', 'deliverer')
        }),
        ('Destinataire', {
            'fields': ('recipient_name', 'recipient_phone')
        }),
        ('Adresses', {
            'fields': ('address_departure', 'address_arrival')
        }),
        ('Détails du colis', {
            'fields': ('weight', 'price', 'description', 'notes')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at', 'delivered_at')
        }),
    )

    inlines = [DeliveryHistoryInline, TransactionInline]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('sender', 'deliverer')


@admin.register(DeliveryHistory)
class DeliveryHistoryAdmin(admin.ModelAdmin):
    """Administration de l'historique de livraison"""
    list_display = ['parcel', 'status', 'location', 'created_at', 'created_by']
    list_filter = ['status', 'created_at']
    search_fields = ['parcel__tracking_number', 'location']
    readonly_fields = ['created_at']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Administration des transactions"""
    list_display = [
        'transaction_id', 'parcel', 'amount',
        'payment_method', 'status', 'created_at'
    ]
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['transaction_id', 'parcel__tracking_number']
    readonly_fields = ['transaction_id', 'created_at', 'completed_at']

    fieldsets = (
        ('Informations de transaction', {
            'fields': ('transaction_id', 'parcel', 'amount', 'status')
        }),
        ('Paiement', {
            'fields': ('payment_method',)
        }),
        ('Dates', {
            'fields': ('created_at', 'completed_at')
        }),
    )
