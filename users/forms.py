from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ProfessionalProfile, ClientProfile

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