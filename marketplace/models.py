from django.db import models
from django.contrib.auth.models import User
import uuid

class TradeCategory(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='bi-tools')
    def __str__(self): return self.name
    class Meta: verbose_name_plural = "Trade Categories"

class TradeSpecialty(models.Model):
    category = models.ForeignKey(TradeCategory, on_delete=models.CASCADE, related_name='specialties')
    name = models.CharField(max_length=100)
    def __str__(self): return f"{self.name} ({self.category.name})"
    class Meta: verbose_name_plural = "Trade Specialties"

class JobRequest(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_requests', null=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    budget = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    location = models.CharField(max_length=100, default='CDMX')
    category = models.ForeignKey(TradeCategory, on_delete=models.SET_NULL, null=True, blank=True)
    specialty = models.ForeignKey(TradeSpecialty, on_delete=models.SET_NULL, null=True, blank=True)
    required_skills = models.TextField(blank=True)
    status = models.CharField(max_length=20, default='OPEN')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Proposal(models.Model):
    job = models.ForeignKey(JobRequest, on_delete=models.CASCADE, related_name='proposals')
    professional = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_time = models.CharField(max_length=100)
    cover_letter = models.TextField(blank=True)
    attached_portfolio = models.ManyToManyField('users.PortfolioItem', blank=True)
    attached_credentials = models.ManyToManyField('users.Credential', blank=True)
    status = models.CharField(max_length=20, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"Propuesta de {self.professional.username if self.professional else 'Anon'} para {self.job.title}"

class ProposalShareLink(models.Model):
    proposal = models.OneToOneField(Proposal, on_delete=models.CASCADE, related_name='share_link')
    token = models.CharField(max_length=64, unique=True, editable=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.token:
            import secrets
            # En producción se debe hashear, para el Hackatón usamos el token directo para facilitar la demo
            self.token = secrets.token_urlsafe(32)[:32]
        super().save(*args, **kwargs)

class Contract(models.Model):
    proposal = models.OneToOneField(Proposal, on_delete=models.PROTECT, related_name='contract')
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contracts_as_client')
    professional = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contracts_as_pro')
    agreed_price = models.DecimalField(max_digits=10, decimal_places=2)
    accepted_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self): return f"Contrato: {self.proposal.job.title}"