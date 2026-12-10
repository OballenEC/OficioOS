from django.shortcuts import render, get_object_or_404
from .models import ProfessionalProfile, Recommendation
from workspace.models import Project
from marketplace.models import Proposal
from django.contrib.auth.models import User

def public_profile(request, user_id=None):
    if user_id:
        profile = get_object_or_404(ProfessionalProfile, user__id=user_id)
    else:
        profile = ProfessionalProfile.objects.first()
        if not profile:
            user, _ = User.objects.get_or_create(username='admin')
            profile = ProfessionalProfile.objects.create(user=user, bio="Electricista certificado.", location="CDMX", rating=4.9, skills="Electricidad, Plomería")
    
    completed_projects = Project.objects.filter(professional=profile.user, status='PAID')
    credentials = profile.credentials.all()
    recommendations = profile.recommendations.all()
    
    return render(request, 'users/profile.html', {
        'profile': profile,
        'completed_projects': completed_projects,
        'credentials': credentials,
        'recommendations': recommendations
    })
