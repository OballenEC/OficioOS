from django.db import models
from django.contrib.auth.models import User
from marketplace.models import JobRequest

class Project(models.Model):
    job = models.OneToOneField(JobRequest, on_delete=models.CASCADE, related_name='project')
    professional = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects_as_pro', null=True)
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects_as_client', null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, default='PENDING') # PENDING, PAID
    skills_used = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Proyecto: {self.job.title}"

class Milestone(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='milestones')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # NUEVO: Precio del hito
    status = models.CharField(max_length=20, default='PENDING') # NUEVO: PENDING, PAID
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} (${self.amount}) - {self.project.job.title}"
