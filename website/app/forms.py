from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Parcel, Transaction


class UserRegistrationForm(UserCreationForm):
    """Formulaire d'inscription utilisateur"""
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    address = forms.CharField(max_length=300, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'user_type', 'phone', 'address']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'user_type': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})


class UserLoginForm(AuthenticationForm):
    """Formulaire de connexion"""
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom d\'utilisateur'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'}))


class ParcelForm(forms.ModelForm):
    """Formulaire de création/modification de colis"""

    class Meta:
        model = Parcel
        fields = [
            'recipient_name', 'recipient_phone',
            'address_departure', 'address_arrival',
            'weight', 'description', 'notes'
        ]
        widgets = {
            'recipient_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du destinataire'}),
            'recipient_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone du destinataire'}),
            'address_departure': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Adresse de départ'}),
            'address_arrival': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Adresse d\'arrivée'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Poids (kg)', 'step': '0.1'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description du contenu'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Notes additionnelles'}),
        }

    def clean_weight(self):
        weight = self.cleaned_data.get('weight')
        if weight and weight < 0.1:
            raise forms.ValidationError("Le poids doit être au moins 0.1 kg")
        return weight


class ParcelSearchForm(forms.Form):
    """Formulaire de recherche de colis"""
    tracking_number = forms.CharField(
        max_length=16,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro de suivi'})
    )
    status = forms.ChoiceField(
        choices=[('', 'Tous les statuts')] + list(Parcel.STATUS_CHOICES),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class ParcelUpdateStatusForm(forms.ModelForm):
    """Formulaire de mise à jour du statut d'un colis"""

    class Meta:
        model = Parcel
        fields = ['status', 'deliverer']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'deliverer': forms.Select(attrs={'class': 'form-control'}),
        }


class TransactionForm(forms.ModelForm):
    """Formulaire de transaction"""

    class Meta:
        model = Transaction
        fields = ['payment_method']
        widgets = {
            'payment_method': forms.Select(attrs={'class': 'form-control'}),
        }
