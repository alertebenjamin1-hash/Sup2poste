# Sup2Poste - Marketplace de Colis 📦

Projet B2 Python - Gestion complète de colis avec marketplace, authentification et tableau de bord.

## 🚀 Installation

### 1. Prérequis
```bash
python 3.10+
pip
```

### 2. Installation des dépendances
```bash
cd website/
pip install -r requirements.txt
```

### 3. Configuration
Le fichier `.env` est déjà configuré avec:
```
SECRET_KEY=...
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 4. Migrations de base de données
```bash
# Supprimer l'ancienne base de données
rm db.sqlite3

# Supprimer les anciennes migrations
rm -rf app/migrations/
mkdir app/migrations
touch app/migrations/__init__.py

# Créer les nouvelles migrations
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate
```

### 5. Créer un superuser
```bash
python manage.py createsuperuser
```

### 6. Lancer le serveur
```bash
python manage.py runserver
```

Accéder à: http://localhost:8000

## 👨‍💻 Auteur

Benjamin

