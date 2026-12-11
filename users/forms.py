from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ProfessionalProfile, ClientProfile
from marketplace.models import TradeSpecialty

class UserRegistrationForm(UserCreationForm):
    USER_TYPE_CHOICES = (
        ('PROFESSIONAL', 'Quiero trabajar / Ofrecer servicios'),
        ('CLIENT', 'Quiero contratar / Buscar profesionales'),
    )
    user_type = forms.ChoiceField(choices=USER_TYPE_CHOICES, widget=forms.RadioSelect(attrs={'class': 'form-check-input'}), label="&iquest;C&oacute;mo quieres usar OficioOS?")
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control bg-light'}))

    class Meta:
        model = User
        fields = ('username', 'email')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field != 'user_type':
                self.fields[field].widget.attrs.update({'class': 'form-control bg-light'})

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