from django.db import models
from django.contrib.auth.models import User
from marketplace.models import TradeSpecialty

class ProfessionalProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)
    is_verified = models.BooleanField(default=False, help_text='Identidad y antecedentes verificados')
    experience_years = models.PositiveIntegerField(default=0)
    skills = models.TextField(blank=True)
    specialties = models.ManyToManyField(TradeSpecialty, blank=True, related_name='professionals')
    
    def __str__(self): return f"Perfil: {self.user.username}"

class PortfolioItem(models.Model):
    professional = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='portfolio')
    title = models.CharField(max_length=255)
    description = models.TextField()
    image = models.ImageField(upload_to='portfolio/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ClientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    company_name = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)
    is_verified = models.BooleanField(default=False, help_text='Identidad y antecedentes verificados')
    
    def __str__(self): return f"Cliente: {self.user.username}"

class Credential(models.Model):
    professional = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='credentials')
    title = models.CharField(max_length=255)
    institution = models.CharField(max_length=255)
    status = models.CharField(max_length=20, default='PENDING')
    image = models.ImageField(upload_to='credentials/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Recommendation(models.Model):
    professional = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='recommendations')
    client_name = models.CharField(max_length=100)
    comment = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)