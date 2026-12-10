from django import forms
from .models import ProfessionalProfile, ClientProfile

class ProfessionalProfileForm(forms.ModelForm):
    class Meta:
        model = ProfessionalProfile
        fields = ['bio', 'location', 'skills']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe tu experiencia, especialidades, etc.'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. CDMX, Guadalajara'}),
            'skills': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej. Electricidad, Plomería, Carpintería'}),
        }
        labels = {
            'bio': 'Sobre mí',
            'location': 'Ubicación',
            'skills': 'Habilidades (separadas por coma)',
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
