from django import forms
from .models import ProfessionalProfile, ClientProfile
from marketplace.models import TradeCategory, TradeSpecialty

class ProfessionalProfileForm(forms.ModelForm):
    specialties = forms.ModelMultipleChoiceField(
        queryset=TradeSpecialty.objects.all(),
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        label="Especialidades (Selecciona todas las que apliquen)"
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