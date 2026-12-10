from django.shortcuts import render, get_object_or_404
from .models import ProfessionalProfile, ClientProfile
from workspace.models import Project
from marketplace.models import JobRequest
from django.contrib.auth.models import User

def professional_profile(request, user_id=None):
    if user_id:
        profile = get_object_or_404(ProfessionalProfile, user__id=user_id)
    else:
        # Si no hay ID, mostramos el perfil del usuario logueado (o el primero para demo)
        profile = ProfessionalProfile.objects.filter(user=request.user).first() or ProfessionalProfile.objects.first()
        if not profile:
            user, _ = User.objects.get_or_create(username='admin')
            profile = ProfessionalProfile.objects.create(user=user, bio="Electricista certificado.", location="CDMX", rating=4.9, skills="Electricidad, Plomería")
    
    completed_projects = Project.objects.filter(professional=profile.user, status='PAID')
    credentials = profile.credentials.all()
    recommendations = profile.recommendations.all()
    
    return render(request, 'users/professional_profile.html', {
        'profile': profile,
        'completed_projects': completed_projects,
        'credentials': credentials,
        'recommendations': recommendations
    })

def client_profile(request, user_id=None):
    if user_id:
        profile = get_object_or_404(ClientProfile, user__id=user_id)
    else:
        profile = ClientProfile.objects.filter(user=request.user).first() or ClientProfile.objects.first()
        if not profile:
            user, _ = User.objects.get_or_create(username='admin')
            profile = ClientProfile.objects.create(user=user, company_name="Constructora del Valle", bio="Buscando profesionales para proyectos residenciales.", location="CDMX", rating=4.8)
    
    # Historial de trabajos publicados por este cliente
    posted_jobs = JobRequest.objects.filter(client=profile.user).order_by('-created_at')
    
    return render(request, 'users/client_profile.html', {
        'profile': profile,
        'posted_jobs': posted_jobs
    })

def talent_search(request):
    # Buscador de profesionales para los clientes (Estilo Upwork)
    query = request.GET.get('q', '')
    profiles = ProfessionalProfile.objects.all()
    
    if query:
        profiles = profiles.filter(skills__icontains=query) | profiles.filter(user__username__icontains=query)
        
    return render(request, 'users/talent_search.html', {'profiles': profiles, 'query': query})

from .forms import ProfessionalProfileForm, ClientProfileForm
from django.shortcuts import redirect
from django.contrib import messages

def edit_professional_profile(request):
    profile, _ = ProfessionalProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfessionalProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil profesional actualizado correctamente.')
            return redirect('my_profile')
    else:
        form = ProfessionalProfileForm(instance=profile)
    return render(request, 'users/edit_profile.html', {'form': form, 'title': 'Editar Perfil Profesional'})

def edit_client_profile(request):
    profile, _ = ClientProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ClientProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil de cliente actualizado correctamente.')
            return redirect('my_client_profile')
    else:
        form = ClientProfileForm(instance=profile)
    return render(request, 'users/edit_profile.html', {'form': form, 'title': 'Editar Perfil de Cliente'})
