from django.db import models
from django.contrib.auth.models import User

class JobRequest(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_requests', null=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    budget = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    location = models.CharField(max_length=100, default='CDMX')
    required_skills = models.TextField(blank=True, help_text="Habilidades requeridas separadas por coma")
    status = models.CharField(max_length=20, default='OPEN')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Proposal(models.Model):
    job = models.ForeignKey(JobRequest, on_delete=models.CASCADE, related_name='proposals')
    professional = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_time = models.CharField(max_length=100)
    status = models.CharField(max_length=20, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Propuesta de {self.professional.username if self.professional else 'Anon'} para {self.job.title}"
