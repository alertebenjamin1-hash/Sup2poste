from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Parcel, User, DeliveryHistory, Transaction
from .forms import (
    UserRegistrationForm, UserLoginForm, ParcelForm,
    ParcelSearchForm, ParcelUpdateStatusForm, TransactionForm
)
from .services import ParcelService, StatisticsService, TransactionService


def index(request):
    """Page d'accueil"""
    return render(request, 'index.html')


def register_view(request):
    """Inscription d'un nouvel utilisateur"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} ! Votre compte a été créé avec succès.')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()

    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    """Connexion utilisateur"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Bon retour, {username} !')
                return redirect('dashboard')
    else:
        form = UserLoginForm()

    return render(request, 'auth/login.html', {'form': form})


@login_required
def logout_view(request):
    """Déconnexion utilisateur"""
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('index')


@login_required
def dashboard_view(request):
    """Tableau de bord utilisateur avec statistiques"""
    stats = StatisticsService.get_dashboard_stats(user=request.user)
    recent_activity = StatisticsService.get_recent_activity(limit=5, user=request.user)
    recent_parcels = ParcelService.get_user_parcels(request.user)[:5]

    context = {
        'stats': stats,
        'recent_activity': recent_activity,
        'recent_parcels': recent_parcels,
    }

    return render(request, 'dashboard.html', context)


@login_required
def parcel_list_view(request):
    """Liste des colis de l'utilisateur"""
    parcels = ParcelService.get_user_parcels(request.user)

    # Recherche et filtrage
    form = ParcelSearchForm(request.GET)
    if form.is_valid():
        tracking_number = form.cleaned_data.get('tracking_number')
        status = form.cleaned_data.get('status')

        parcels = ParcelService.search_parcels(
            tracking_number=tracking_number,
            status=status,
            user=request.user
        )

    context = {
        'parcels': parcels,
        'form': form,
        'total_count': parcels.count(),
    }

    return render(request, 'parcels/list.html', context)


@login_required
def parcel_detail_view(request, tracking_number):
    """Détail d'un colis"""
    parcel = get_object_or_404(Parcel, tracking_number=tracking_number)

    # Vérifier que l'utilisateur a le droit de voir ce colis
    if not (parcel.sender == request.user or parcel.deliverer == request.user or request.user.is_staff):
        messages.error(request, "Vous n'avez pas accès à ce colis.")
        return redirect('parcel_list')

    history = parcel.history.all()

    context = {
        'parcel': parcel,
        'history': history,
    }

    return render(request, 'parcels/detail.html', context)


@login_required
def parcel_create_view(request):
    """Création d'un nouveau colis"""
    if request.method == 'POST':
        form = ParcelForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            parcel = ParcelService.create_parcel(sender=request.user, data=data)

            messages.success(
                request,
                f'Colis créé avec succès ! Numéro de suivi: {parcel.tracking_number}'
            )
            return redirect('parcel_detail', tracking_number=parcel.tracking_number)
    else:
        form = ParcelForm()

    context = {
        'form': form,
        'title': 'Créer un nouveau colis',
    }

    return render(request, 'parcels/form.html', context)


@login_required
def parcel_update_view(request, tracking_number):
    """Modification d'un colis"""
    parcel = get_object_or_404(Parcel, tracking_number=tracking_number)

    # Seul l'expéditeur peut modifier
    if parcel.sender != request.user and not request.user.is_staff:
        messages.error(request, "Vous ne pouvez pas modifier ce colis.")
        return redirect('parcel_detail', tracking_number=tracking_number)

    # Ne peut pas modifier un colis déjà envoyé
    if parcel.status > 0:
        messages.error(request, "Ce colis ne peut plus être modifié.")
        return redirect('parcel_detail', tracking_number=tracking_number)

    if request.method == 'POST':
        form = ParcelForm(request.POST, instance=parcel)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colis modifié avec succès !')
            return redirect('parcel_detail', tracking_number=tracking_number)
    else:
        form = ParcelForm(instance=parcel)

    context = {
        'form': form,
        'parcel': parcel,
        'title': f'Modifier le colis {tracking_number}',
    }

    return render(request, 'parcels/form.html', context)


@login_required
def parcel_delete_view(request, tracking_number):
    """Suppression d'un colis"""
    parcel = get_object_or_404(Parcel, tracking_number=tracking_number)

    # Seul l'expéditeur peut supprimer
    if parcel.sender != request.user and not request.user.is_staff:
        messages.error(request, "Vous ne pouvez pas supprimer ce colis.")
        return redirect('parcel_detail', tracking_number=tracking_number)

    # Ne peut pas supprimer un colis déjà envoyé
    if parcel.status > 0:
        messages.error(request, "Ce colis ne peut pas être supprimé.")
        return redirect('parcel_detail', tracking_number=tracking_number)

    if request.method == 'POST':
        parcel.delete()
        messages.success(request, 'Colis supprimé avec succès.')
        return redirect('parcel_list')

    return render(request, 'parcels/delete_confirm.html', {'parcel': parcel})


def parcel_track_public_view(request):
    """Suivi public d'un colis (sans authentification)"""
    parcel = None
    tracking_number = request.GET.get('tracking_number', '')

    if tracking_number:
        try:
            parcel = Parcel.objects.get(tracking_number=tracking_number)
        except Parcel.DoesNotExist:
            messages.error(request, f'Aucun colis trouvé avec le numéro {tracking_number}')

    context = {
        'parcel': parcel,
        'tracking_number': tracking_number,
    }

    return render(request, 'parcels/track.html', context)


@login_required
def parcel_update_status_view(request, tracking_number):
    """Mise à jour du statut d'un colis (pour livreurs/admin)"""
    parcel = get_object_or_404(Parcel, tracking_number=tracking_number)

    # Seuls les livreurs et admin peuvent modifier le statut
    if not (request.user.is_deliverer or request.user.is_staff):
        messages.error(request, "Vous n'avez pas la permission de modifier le statut.")
        return redirect('parcel_detail', tracking_number=tracking_number)

    if request.method == 'POST':
        form = ParcelUpdateStatusForm(request.POST, instance=parcel)
        if form.is_valid():
            new_status = form.cleaned_data['status']
            ParcelService.update_parcel_status(
                parcel=parcel,
                new_status=new_status,
                location=request.POST.get('location', ''),
                notes=request.POST.get('notes', ''),
                user=request.user
            )
            messages.success(request, 'Statut mis à jour avec succès !')
            return redirect('parcel_detail', tracking_number=tracking_number)
    else:
        form = ParcelUpdateStatusForm(instance=parcel)

    context = {
        'form': form,
        'parcel': parcel,
    }

    return render(request, 'parcels/update_status.html', context)
