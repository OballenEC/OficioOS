from django import forms
from .models import ProfessionalProfile, ClientProfile
from marketplace.models import TradeSpecialty

class ProfessionalProfileForm(forms.ModelForm):
    specialties = forms.ModelMultipleChoiceField(
        queryset=TradeSpecialty.objects.all(),
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': '8'}),
        required=False,
        label="Especialidades (Mantén presionado Ctrl para seleccionar varias)"
    )
    
    class Meta:
        model = ProfessionalProfile
        fields = ['bio', 'location', 'experience_years', 'skills']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'skills': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. PLC, Redes, etc.'}),
        }

class ClientProfileForm(forms.ModelForm):
    class Meta:
        model = ClientProfile
        fields = ['company_name', 'bio', 'location']
        widgets = {
            'company_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
        }
