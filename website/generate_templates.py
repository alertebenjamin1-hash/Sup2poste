#!/usr/bin/env python3
"""
Script pour générer tous les templates HTML manquants
"""

import os

# Templates à créer
TEMPLATES = {
    'auth/login.html': '''{% extends 'base.html' %}

{% block title %}Connexion - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-5">
    <div class="row justify-content-center">
        <div class="col-md-6">
            <div class="card shadow-lg">
                <div class="card-body p-5">
                    <h2 class="text-center mb-4">
                        <i class="bi bi-box-arrow-in-right"></i> Connexion
                    </h2>

                    <form method="post">
                        {% csrf_token %}

                        {% if form.non_field_errors %}
                            <div class="alert alert-danger">
                                {{ form.non_field_errors }}
                            </div>
                        {% endif %}

                        <div class="mb-3">
                            {{ form.username.label_tag }}
                            {{ form.username }}
                            {% if form.username.errors %}
                                <div class="text-danger">{{ form.username.errors }}</div>
                            {% endif %}
                        </div>

                        <div class="mb-3">
                            {{ form.password.label_tag }}
                            {{ form.password }}
                            {% if form.password.errors %}
                                <div class="text-danger">{{ form.password.errors }}</div>
                            {% endif %}
                        </div>

                        <button type="submit" class="btn btn-primary w-100 mb-3">
                            <i class="bi bi-box-arrow-in-right"></i> Se connecter
                        </button>
                    </form>

                    <hr>
                    <p class="text-center mb-0">
                        Pas encore de compte ?
                        <a href="{% url 'register' %}">S'inscrire</a>
                    </p>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'auth/register.html': '''{% extends 'base.html' %}

{% block title %}Inscription - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-5">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card shadow-lg">
                <div class="card-body p-5">
                    <h2 class="text-center mb-4">
                        <i class="bi bi-person-plus"></i> Créer un compte
                    </h2>

                    <form method="post">
                        {% csrf_token %}

                        <div class="row">
                            <div class="col-md-6 mb-3">
                                {{ form.username.label_tag }}
                                {{ form.username }}
                                {% if form.username.errors %}
                                    <div class="text-danger">{{ form.username.errors }}</div>
                                {% endif %}
                            </div>

                            <div class="col-md-6 mb-3">
                                {{ form.email.label_tag }}
                                {{ form.email }}
                                {% if form.email.errors %}
                                    <div class="text-danger">{{ form.email.errors }}</div>
                                {% endif %}
                            </div>
                        </div>

                        <div class="mb-3">
                            {{ form.user_type.label_tag }}
                            {{ form.user_type }}
                            {% if form.user_type.errors %}
                                <div class="text-danger">{{ form.user_type.errors }}</div>
                            {% endif %}
                        </div>

                        <div class="row">
                            <div class="col-md-6 mb-3">
                                {{ form.phone.label_tag }}
                                {{ form.phone }}
                            </div>

                            <div class="col-md-6 mb-3">
                                {{ form.address.label_tag }}
                                {{ form.address }}
                            </div>
                        </div>

                        <div class="row">
                            <div class="col-md-6 mb-3">
                                {{ form.password1.label_tag }}
                                {{ form.password1 }}
                                {% if form.password1.errors %}
                                    <div class="text-danger">{{ form.password1.errors }}</div>
                                {% endif %}
                            </div>

                            <div class="col-md-6 mb-3">
                                {{ form.password2.label_tag }}
                                {{ form.password2 }}
                                {% if form.password2.errors %}
                                    <div class="text-danger">{{ form.password2.errors }}</div>
                                {% endif %}
                            </div>
                        </div>

                        <button type="submit" class="btn btn-primary w-100 mb-3">
                            <i class="bi bi-person-plus"></i> S'inscrire
                        </button>
                    </form>

                    <hr>
                    <p class="text-center mb-0">
                        Déjà un compte ?
                        <a href="{% url 'login' %}">Se connecter</a>
                    </p>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'dashboard.html': '''{% extends 'base.html' %}

{% block title %}Tableau de bord - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-4">
    <h1 class="mb-4">
        <i class="bi bi-speedometer2"></i> Tableau de bord
    </h1>

    <!-- Statistiques -->
    <div class="row g-4 mb-4">
        <div class="col-md-3">
            <div class="card stat-card h-100">
                <div class="card-body">
                    <h6 class="text-muted">Total colis</h6>
                    <h2 class="mb-0">{{ stats.total_parcels }}</h2>
                </div>
            </div>
        </div>

        <div class="col-md-3">
            <div class="card stat-card h-100">
                <div class="card-body">
                    <h6 class="text-muted">Livrés</h6>
                    <h2 class="mb-0 text-success">{{ stats.delivered_parcels }}</h2>
                </div>
            </div>
        </div>

        <div class="col-md-3">
            <div class="card stat-card h-100">
                <div class="card-body">
                    <h6 class="text-muted">En cours</h6>
                    <h2 class="mb-0 text-primary">{{ stats.pending_parcels }}</h2>
                </div>
            </div>
        </div>

        <div class="col-md-3">
            <div class="card stat-card h-100">
                <div class="card-body">
                    <h6 class="text-muted">Problèmes</h6>
                    <h2 class="mb-0 text-danger">{{ stats.problem_parcels }}</h2>
                </div>
            </div>
        </div>
    </div>

    <!-- Colis récents et activité -->
    <div class="row g-4">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header bg-white">
                    <h5 class="mb-0"><i class="bi bi-box-seam"></i> Colis récents</h5>
                </div>
                <div class="card-body">
                    {% if recent_parcels %}
                        <div class="table-responsive">
                            <table class="table table-hover">
                                <thead>
                                    <tr>
                                        <th>N° Suivi</th>
                                        <th>Destinataire</th>
                                        <th>Statut</th>
                                        <th>Date</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for parcel in recent_parcels %}
                                        <tr>
                                            <td>
                                                <a href="{% url 'parcel_detail' parcel.tracking_number %}">
                                                    <code>{{ parcel.tracking_number }}</code>
                                                </a>
                                            </td>
                                            <td>{{ parcel.recipient_name }}</td>
                                            <td>
                                                <span class="status-badge status-{{ parcel.status }}">
                                                    {{ parcel.get_status_display }}
                                                </span>
                                            </td>
                                            <td>{{ parcel.created_at|date:"d/m/Y" }}</td>
                                        </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                        <a href="{% url 'parcel_list' %}" class="btn btn-sm btn-outline-primary">
                            Voir tous les colis <i class="bi bi-arrow-right"></i>
                        </a>
                    {% else %}
                        <p class="text-muted">Aucun colis pour le moment.</p>
                        <a href="{% url 'parcel_create' %}" class="btn btn-primary">
                            <i class="bi bi-plus-circle"></i> Créer un colis
                        </a>
                    {% endif %}
                </div>
            </div>
        </div>

        <div class="col-md-4">
            <div class="card">
                <div class="card-header bg-white">
                    <h5 class="mb-0"><i class="bi bi-activity"></i> Activité récente</h5>
                </div>
                <div class="card-body">
                    {% if recent_activity %}
                        <div class="timeline">
                            {% for activity in recent_activity %}
                                <div class="mb-3">
                                    <small class="text-muted">{{ activity.created_at|date:"d/m H:i" }}</small>
                                    <p class="mb-0">
                                        <span class="status-badge status-{{ activity.status }}">
                                            {{ activity.get_status_display }}
                                        </span>
                                        <br>
                                        <small><code>{{ activity.parcel.tracking_number }}</code></small>
                                    </p>
                                </div>
                            {% endfor %}
                        </div>
                    {% else %}
                        <p class="text-muted">Aucune activité récente.</p>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'parcels/list.html': '''{% extends 'base.html' %}

{% block title %}Mes colis - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1><i class="bi bi-box-seam"></i> Mes colis ({{ total_count }})</h1>
        <a href="{% url 'parcel_create' %}" class="btn btn-primary">
            <i class="bi bi-plus-circle"></i> Nouveau colis
        </a>
    </div>

    <!-- Recherche -->
    <div class="card mb-4">
        <div class="card-body">
            <form method="get" class="row g-3">
                <div class="col-md-6">
                    {{ form.tracking_number.label_tag }}
                    {{ form.tracking_number }}
                </div>
                <div class="col-md-4">
                    {{ form.status.label_tag }}
                    {{ form.status }}
                </div>
                <div class="col-md-2 d-flex align-items-end">
                    <button type="submit" class="btn btn-primary w-100">
                        <i class="bi bi-search"></i> Rechercher
                    </button>
                </div>
            </form>
        </div>
    </div>

    <!-- Liste des colis -->
    {% if parcels %}
        <div class="card">
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>N° Suivi</th>
                                <th>Destinataire</th>
                                <th>Départ</th>
                                <th>Arrivée</th>
                                <th>Statut</th>
                                <th>Prix</th>
                                <th>Date</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for parcel in parcels %}
                                <tr>
                                    <td>
                                        <a href="{% url 'parcel_detail' parcel.tracking_number %}">
                                            <code class="tracking-number">{{ parcel.tracking_number }}</code>
                                        </a>
                                    </td>
                                    <td>{{ parcel.recipient_name }}</td>
                                    <td>{{ parcel.address_departure|truncatechars:30 }}</td>
                                    <td>{{ parcel.address_arrival|truncatechars:30 }}</td>
                                    <td>
                                        <span class="status-badge status-{{ parcel.status }}">
                                            {{ parcel.get_status_display }}
                                        </span>
                                    </td>
                                    <td>{{ parcel.price }} €</td>
                                    <td>{{ parcel.created_at|date:"d/m/Y" }}</td>
                                    <td>
                                        <a href="{% url 'parcel_detail' parcel.tracking_number %}"
                                           class="btn btn-sm btn-outline-primary" title="Détails">
                                            <i class="bi bi-eye"></i>
                                        </a>
                                    </td>
                                </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    {% else %}
        <div class="alert alert-info">
            <i class="bi bi-info-circle"></i> Aucun colis trouvé.
            <a href="{% url 'parcel_create' %}" class="alert-link">Créer un colis</a>
        </div>
    {% endif %}
</div>
{% endblock %}
''',

    'parcels/detail.html': '''{% extends 'base.html' %}

{% block title %}Colis {{ parcel.tracking_number }} - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
        <h1><i class="bi bi-box-seam"></i> Détails du colis</h1>
        <a href="{% url 'parcel_list' %}" class="btn btn-outline-secondary">
            <i class="bi bi-arrow-left"></i> Retour
        </a>
    </div>

    <div class="row g-4">
        <!-- Informations principales -->
        <div class="col-md-8">
            <div class="card mb-4">
                <div class="card-header bg-white">
                    <div class="d-flex justify-content-between align-items-center">
                        <h5 class="mb-0">
                            <code class="tracking-number">{{ parcel.tracking_number }}</code>
                        </h5>
                        <span class="status-badge status-{{ parcel.status }}">
                            {{ parcel.get_status_display }}
                        </span>
                    </div>
                </div>
                <div class="card-body">
                    <div class="row mb-3">
                        <div class="col-md-6">
                            <h6><i class="bi bi-geo-alt"></i> Adresse de départ</h6>
                            <p>{{ parcel.address_departure }}</p>
                        </div>
                        <div class="col-md-6">
                            <h6><i class="bi bi-geo-alt-fill"></i> Adresse d'arrivée</h6>
                            <p>{{ parcel.address_arrival }}</p>
                        </div>
                    </div>

                    <div class="row mb-3">
                        <div class="col-md-6">
                            <h6><i class="bi bi-person"></i> Destinataire</h6>
                            <p>{{ parcel.recipient_name }}<br>
                            <small class="text-muted">{{ parcel.recipient_phone }}</small></p>
                        </div>
                        <div class="col-md-6">
                            <h6><i class="bi bi-person-badge"></i> Expéditeur</h6>
                            <p>{{ parcel.sender.username }}</p>
                        </div>
                    </div>

                    <div class="row">
                        <div class="col-md-4">
                            <h6><i class="bi bi-box"></i> Poids</h6>
                            <p>{{ parcel.weight }} kg</p>
                        </div>
                        <div class="col-md-4">
                            <h6><i class="bi bi-cash"></i> Prix</h6>
                            <p class="h5 text-primary">{{ parcel.price }} €</p>
                        </div>
                        <div class="col-md-4">
                            <h6><i class="bi bi-calendar"></i> Date de création</h6>
                            <p>{{ parcel.created_at|date:"d/m/Y H:i" }}</p>
                        </div>
                    </div>

                    {% if parcel.description %}
                        <div class="mt-3">
                            <h6><i class="bi bi-card-text"></i> Description</h6>
                            <p>{{ parcel.description }}</p>
                        </div>
                    {% endif %}

                    <!-- Actions -->
                    <div class="mt-4">
                        {% if parcel.sender == user and parcel.status == 0 %}
                            <a href="{% url 'parcel_update' parcel.tracking_number %}"
                               class="btn btn-warning">
                                <i class="bi bi-pencil"></i> Modifier
                            </a>
                            <a href="{% url 'parcel_delete' parcel.tracking_number %}"
                               class="btn btn-danger">
                                <i class="bi bi-trash"></i> Supprimer
                            </a>
                        {% endif %}

                        {% if user.is_deliverer or user.is_staff %}
                            <a href="{% url 'parcel_update_status' parcel.tracking_number %}"
                               class="btn btn-primary">
                                <i class="bi bi-arrow-repeat"></i> Mettre à jour le statut
                            </a>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>

        <!-- Historique -->
        <div class="col-md-4">
            <div class="card">
                <div class="card-header bg-white">
                    <h5 class="mb-0"><i class="bi bi-clock-history"></i> Historique</h5>
                </div>
                <div class="card-body">
                    {% if history %}
                        {% for h in history %}
                            <div class="border-start border-3 ps-3 mb-3">
                                <span class="status-badge status-{{ h.status }}">
                                    {{ h.get_status_display }}
                                </span>
                                <p class="mb-0 mt-2">
                                    <small class="text-muted">
                                        {{ h.created_at|date:"d/m/Y H:i" }}
                                    </small>
                                </p>
                                {% if h.location %}
                                    <p class="mb-0"><small><i class="bi bi-geo-alt"></i> {{ h.location }}</small></p>
                                {% endif %}
                                {% if h.notes %}
                                    <p class="mb-0"><small>{{ h.notes }}</small></p>
                                {% endif %}
                            </div>
                        {% endfor %}
                    {% else %}
                        <p class="text-muted">Aucun historique.</p>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'parcels/form.html': '''{% extends 'base.html' %}

{% block title %}{{ title }} - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-4">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card">
                <div class="card-header bg-white">
                    <h3 class="mb-0">{{ title }}</h3>
                </div>
                <div class="card-body">
                    <form method="post">
                        {% csrf_token %}

                        <div class="row">
                            <div class="col-md-6 mb-3">
                                {{ form.recipient_name.label_tag }}
                                {{ form.recipient_name }}
                                {% if form.recipient_name.errors %}
                                    <div class="text-danger">{{ form.recipient_name.errors }}</div>
                                {% endif %}
                            </div>

                            <div class="col-md-6 mb-3">
                                {{ form.recipient_phone.label_tag }}
                                {{ form.recipient_phone }}
                                {% if form.recipient_phone.errors %}
                                    <div class="text-danger">{{ form.recipient_phone.errors }}</div>
                                {% endif %}
                            </div>
                        </div>

                        <div class="mb-3">
                            {{ form.address_departure.label_tag }}
                            {{ form.address_departure }}
                            {% if form.address_departure.errors %}
                                <div class="text-danger">{{ form.address_departure.errors }}</div>
                            {% endif %}
                        </div>

                        <div class="mb-3">
                            {{ form.address_arrival.label_tag }}
                            {{ form.address_arrival }}
                            {% if form.address_arrival.errors %}
                                <div class="text-danger">{{ form.address_arrival.errors }}</div>
                            {% endif %}
                        </div>

                        <div class="mb-3">
                            {{ form.weight.label_tag }}
                            {{ form.weight }}
                            <small class="text-muted">Le prix sera calculé automatiquement (5€ + 2€/kg)</small>
                            {% if form.weight.errors %}
                                <div class="text-danger">{{ form.weight.errors }}</div>
                            {% endif %}
                        </div>

                        <div class="mb-3">
                            {{ form.description.label_tag }}
                            {{ form.description }}
                            {% if form.description.errors %}
                                <div class="text-danger">{{ form.description.errors }}</div>
                            {% endif %}
                        </div>

                        <div class="mb-3">
                            {{ form.notes.label_tag }}
                            {{ form.notes }}
                        </div>

                        <div class="d-flex gap-2">
                            <button type="submit" class="btn btn-primary">
                                <i class="bi bi-check-circle"></i> Enregistrer
                            </button>
                            <a href="{% url 'parcel_list' %}" class="btn btn-outline-secondary">
                                Annuler
                            </a>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'parcels/track.html': '''{% extends 'base.html' %}

{% block title %}Suivre un colis - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-5">
    <div class="row justify-content-center">
        <div class="col-md-8">
            <div class="card shadow-lg">
                <div class="card-body p-5">
                    <h2 class="text-center mb-4">
                        <i class="bi bi-search"></i> Suivre votre colis
                    </h2>

                    <form method="get" class="mb-4">
                        <div class="input-group input-group-lg">
                            <input type="text"
                                   name="tracking_number"
                                   class="form-control"
                                   placeholder="Entrez votre numéro de suivi (ex: SP123456789012)"
                                   value="{{ tracking_number }}"
                                   required>
                            <button class="btn btn-primary" type="submit">
                                <i class="bi bi-search"></i> Rechercher
                            </button>
                        </div>
                    </form>

                    {% if parcel %}
                        <div class="alert alert-info">
                            <h5><i class="bi bi-box-seam"></i> Colis trouvé !</h5>
                            <p class="mb-0">N° de suivi: <code class="tracking-number">{{ parcel.tracking_number }}</code></p>
                        </div>

                        <div class="card mb-3">
                            <div class="card-body">
                                <div class="d-flex justify-content-between align-items-center mb-3">
                                    <h5>Statut actuel:</h5>
                                    <span class="status-badge status-{{ parcel.status }}">
                                        {{ parcel.get_status_display }}
                                    </span>
                                </div>

                                <p><strong>De:</strong> {{ parcel.address_departure }}</p>
                                <p><strong>À:</strong> {{ parcel.address_arrival }}</p>
                                <p><strong>Destinataire:</strong> {{ parcel.recipient_name }}</p>
                                <p><strong>Date d'envoi:</strong> {{ parcel.created_at|date:"d/m/Y H:i" }}</p>
                            </div>
                        </div>

                        {% if user.is_authenticated %}
                            <a href="{% url 'parcel_detail' parcel.tracking_number %}" class="btn btn-primary w-100">
                                <i class="bi bi-eye"></i> Voir tous les détails
                            </a>
                        {% endif %}
                    {% elif tracking_number %}
                        <div class="alert alert-warning">
                            <i class="bi bi-exclamation-triangle"></i>
                            Aucun colis trouvé avec ce numéro de suivi.
                        </div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',

    'parcels/delete_confirm.html': '''{% extends 'base.html' %}

{% block title %}Supprimer le colis - Sup2Poste{% endblock %}

{% block content %}
<div class="container my-5">
    <div class="row justify-content-center">
        <div class="col-md-6">
            <div class="card">
                <div class="card-header bg-danger text-white">
                    <h4 class="mb-0"><i class="bi bi-trash"></i> Confirmer la suppression</h4>
                </div>
                <div class="card-body">
                    <p>Êtes-vous sûr de vouloir supprimer le colis suivant ?</p>

                    <div class="alert alert-warning">
                        <strong>N° de suivi:</strong> <code>{{ parcel.tracking_number }}</code><br>
                        <strong>Destinataire:</strong> {{ parcel.recipient_name }}<br>
                        <strong>Prix:</strong> {{ parcel.price }} €
                    </div>

                    <p class="text-danger">
                        <i class="bi bi-exclamation-triangle"></i>
                        Cette action est irréversible !
                    </p>

                    <form method="post">
                        {% csrf_token %}
                        <div class="d-flex gap-2">
                            <button type="submit" class="btn btn-danger">
                                <i class="bi bi-trash"></i> Oui, supprimer
                            </button>
                            <a href="{% url 'parcel_detail' parcel.tracking_number %}" class="btn btn-secondary">
                                Annuler
                            </a>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
'''
}

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(base_dir, 'website', 'template')

    for template_path, content in TEMPLATES.items():
        full_path = os.path.join(template_dir, template_path)

        # Créer les dossiers si nécessaire
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        # Écrire le template
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✅ Créé: {template_path}")

    print("\n🎉 Tous les templates ont été générés avec succès!")
    print("\n📝 Étapes suivantes:")
    print("1. cd website/")
    print("2. rm db.sqlite3 && rm -rf app/migrations/ && mkdir app/migrations && touch app/migrations/__init__.py")
    print("3. python manage.py makemigrations")
    print("4. python manage.py migrate")
    print("5. python manage.py createsuperuser")
    print("6. python manage.py runserver")

if __name__ == '__main__':
    main()
