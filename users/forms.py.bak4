from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ProfessionalProfile, ClientProfile
from marketplace.models import TradeSpecialty

class ClientRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email", widget=forms.EmailInput(attrs={'class': 'form-control bg-light'}))
    first_name = forms.CharField(max_length=150, required=True, label="Nombre", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))
    last_name = forms.CharField(max_length=150, required=True, label="Apellido", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))
    company_name = forms.CharField(max_length=255, required=False, label="Empresa (opcional)", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))
    location = forms.CharField(max_length=255, required=True, label="Ciudad / País", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control bg-light'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control bg-light'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control bg-light'})

class ProfessionalRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Email", widget=forms.EmailInput(attrs={'class': 'form-control bg-light'}))
    first_name = forms.CharField(max_length=150, required=True, label="Nombre", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))
    last_name = forms.CharField(max_length=150, required=True, label="Apellido", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))
    location = forms.CharField(max_length=255, required=True, label="Ciudad / País", widget=forms.TextInput(attrs={'class': 'form-control bg-light'}))
    primary_specialty = forms.ModelChoiceField(queryset=TradeSpecialty.objects.all(), required=False, label="Especialidad principal (opcional)", widget=forms.Select(attrs={'class': 'form-select bg-light'}))

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control bg-light'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control bg-light'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control bg-light'})

class ProfessionalProfileForm(forms.ModelForm):
    specialties = forms.ModelMultipleChoiceField(
        queryset=TradeSpecialty.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        label="Especialidades"
    )
    class Meta:
        model = ProfessionalProfile
        fields = ['bio', 'location', 'experience_years', 'skills']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'skills': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. PLC, Redes, Domótica'}),
        }

class ClientProfileForm(forms.ModelForm):
    class Meta:
        model = ClientProfile
        fields = ['company_name', 'bio', 'location']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
        }