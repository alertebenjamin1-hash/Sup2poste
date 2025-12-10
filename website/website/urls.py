"""
URL configuration for website project.
"""
from django.contrib import admin
from django.urls import path
from app import views

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls, name='admin'),

    # Pages publiques
    path('', views.index, name='index'),
    path('suivre/', views.parcel_track_public_view, name='parcel_track'),

    # Authentification
    path('inscription/', views.register_view, name='register'),
    path('connexion/', views.login_view, name='login'),
    path('deconnexion/', views.logout_view, name='logout'),

    # Dashboard
    path('tableau-de-bord/', views.dashboard_view, name='dashboard'),

    # Gestion des colis
    path('colis/', views.parcel_list_view, name='parcel_list'),
    path('colis/nouveau/', views.parcel_create_view, name='parcel_create'),
    path('colis/<str:tracking_number>/', views.parcel_detail_view, name='parcel_detail'),
    path('colis/<str:tracking_number>/modifier/', views.parcel_update_view, name='parcel_update'),
    path('colis/<str:tracking_number>/supprimer/', views.parcel_delete_view, name='parcel_delete'),
    path('colis/<str:tracking_number>/statut/', views.parcel_update_status_view, name='parcel_update_status'),
]
