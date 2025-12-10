#!/usr/bin/env python
"""
Script pour créer des données de démonstration
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'website.settings')
django.setup()

from app.models import User, Parcel
from decimal import Decimal

def create_demo_data():
    print("🚀 Création des données de démonstration...")

    # 1. Créer un superuser
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@sup2poste.fr',
            password='admin123',
            user_type='admin',
            phone='0601020304',
            address='1 Rue Admin, Paris'
        )
        print(f" Admin créé: admin / admin123")
    else:
        admin = User.objects.get(username='admin')
        print(f"ℹ  Admin existe déjà")

    # 2. Créer un client
    if not User.objects.filter(username='client1').exists():
        client = User.objects.create_user(
            username='client1',
            email='client@example.com',
            password='client123',
            user_type='client',
            phone='0612345678',
            address='10 Rue du Client, Lyon'
        )
        print(f" Client créé: client1 / client123")
    else:
        client = User.objects.get(username='client1')
        print(f"ℹ Client existe déjà")

    # 3. Créer un livreur
    if not User.objects.filter(username='livreur1').exists():
        deliverer = User.objects.create_user(
            username='livreur1',
            email='livreur@example.com',
            password='livreur123',
            user_type='deliverer',
            phone='0698765432',
            address='5 Avenue du Livreur, Marseille'
        )
        print(f" Livreur créé: livreur1 / livreur123")
    else:
        deliverer = User.objects.get(username='livreur1')
        print(f"ℹ  Livreur existe déjà")

    # 4. Créer des colis d'exemple
    if Parcel.objects.count() < 5:
        parcels_data = [
            {
                'recipient_name': 'Jean Dupont',
                'recipient_phone': '0612345678',
                'address_departure': 'Paris, 75001',
                'address_arrival': 'Lyon, 69001',
                'weight': Decimal('2.5'),
                'description': 'Livres et documents',
                'status': 1
            },
            {
                'recipient_name': 'Marie Martin',
                'recipient_phone': '0687654321',
                'address_departure': 'Lyon, 69002',
                'address_arrival': 'Marseille, 13001',
                'weight': Decimal('5.0'),
                'description': 'Vêtements',
                'status': 2
            },
            {
                'recipient_name': 'Pierre Durant',
                'recipient_phone': '0623456789',
                'address_departure': 'Marseille, 13002',
                'address_arrival': 'Toulouse, 31000',
                'weight': Decimal('1.5'),
                'description': 'Électronique',
                'status': 3
            },
            {
                'recipient_name': 'Sophie Lefebvre',
                'recipient_phone': '0645678901',
                'address_departure': 'Toulouse, 31001',
                'address_arrival': 'Bordeaux, 33000',
                'weight': Decimal('3.0'),
                'description': 'Cadeaux',
                'status': 4
            },
            {
                'recipient_name': 'Luc Bernard',
                'recipient_phone': '0656789012',
                'address_departure': 'Bordeaux, 33001',
                'address_arrival': 'Nantes, 44000',
                'weight': Decimal('4.5'),
                'description': 'Mobilier léger',
                'status': 0
            },
        ]

        for data in parcels_data:
            parcel = Parcel.objects.create(sender=client, **data)
            print(f" Colis créé: {parcel.tracking_number} ({parcel.get_status_display()})")
    else:
        print(f"ℹ  {Parcel.objects.count()} colis existent déjà")

    print("\n" + "="*60)
    print(" Données de démonstration créées avec succès!")
    print("="*60)
    print("\n COMPTES CRÉÉS:")
    print("\n1. Admin (accès complet)")
    print("   Username: admin")
    print("   Password: admin123")
    print("   URL: http://localhost:8000/admin")

    print("\n2. Client (création de colis)")
    print("   Username: client1")
    print("   Password: client123")

    print("\n3. Livreur (mise à jour des statuts)")
    print("   Username: livreur1")
    print("   Password: livreur123")

    print("\n ACCÈS:")
    print("   Application: http://localhost:8000")
    print("   Admin: http://localhost:8000/admin")

    print("\n COLIS:")
    print(f"   {Parcel.objects.count()} colis créés pour la démo")

if __name__ == '__main__':
    create_demo_data()
