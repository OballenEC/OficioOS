from django.db import models
from django.contrib.auth.models import User
from marketplace.models import JobRequest
from users.models import Recommendation

class Project(models.Model):
    job = models.OneToOneField(JobRequest, on_delete=models.CASCADE, related_name='project')
    professional = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects_as_pro', null=True)
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects_as_client', null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Proyecto: {self.job.title}"

class Milestone(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='milestones')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, default='PENDING')
    is_completed = models.BooleanField(default=False)
    evidence_notes = models.TextField(blank=True)
    evidence_image_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class ProjectMessage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Msg de {self.sender.username} en {self.project.job.title}"