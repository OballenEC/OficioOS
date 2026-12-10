from django.shortcuts import render, get_object_or_404, redirect
from .models import ProfessionalProfile, ClientProfile
from .forms import ProfessionalProfileForm, ClientProfileForm
from workspace.models import Project, Milestone
from marketplace.models import JobRequest, TradeCategory, TradeSpecialty
import json
from django.contrib.auth.models import User
from django.contrib import messages

def professional_profile(request, user_id=None):
    if user_id:
        profile = get_object_or_404(ProfessionalProfile, user__id=user_id)
    else:
        profile = ProfessionalProfile.objects.filter(user=request.user).first() or ProfessionalProfile.objects.first()
        if not profile:
            user, _ = User.objects.get_or_create(username='admin')
            profile = ProfessionalProfile.objects.create(user=user, bio="Electricista certificado.", location="CDMX", rating=4.9, skills="Electricidad, PlomerÃ­a", experience_years=5)
    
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
            profile = ClientProfile.objects.create(user=user, company_name="Constructora del Valle", bio="Buscando profesionales.", location="CDMX", rating=4.8)
    
    posted_jobs = JobRequest.objects.filter(client=profile.user).order_by('-created_at')
    
    return render(request, 'users/client_profile.html', {
        'profile': profile,
        'posted_jobs': posted_jobs
    })

def talent_search(request):
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    category_id = request.GET.get('category', '')
    specialty_id = request.GET.get('specialty', '')
    
    profiles = ProfessionalProfile.objects.all()
    
    if query:
        profiles = profiles.filter(skills__icontains=query) | profiles.filter(user__username__icontains=query)
    if location:
        profiles = profiles.filter(location__icontains=location)
    if category_id:
        profiles = profiles.filter(specialties__category_id=category_id)
    if specialty_id:
        profiles = profiles.filter(specialties__id=specialty_id)
        
    categories = TradeCategory.objects.all()
    specialties_json = {}
    for cat in categories:
        specialties_json[cat.id] = [{'id': s.id, 'name': s.name} for s in cat.specialties.all()]

    return render(request, 'users/talent_search.html', {
        'profiles': profiles.distinct(), 
        'query': query,
        'location_query': location,
        'category_query': category_id,
        'specialty_query': specialty_id,
        'categories': categories,
        'specialties_json': json.dumps(specialties_json)
    })

def invite_professional(request, user_id):
    # LÃ³gica para que un cliente invite directamente a un profesional
    professional_user = get_object_or_404(User, id=user_id)
    
    # Aseguramos que el cliente tenga perfil
    client_profile, _ = ClientProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        budget = request.POST.get('budget')
        
        # Creamos el JobRequest
        job = JobRequest.objects.create(
            title=title,
            description=description,
            budget=budget,
            location=client_profile.location or 'CDMX',
            client=request.user,
            status='IN_PROGRESS'
        )
        
        # Creamos el Proyecto directamente asignado al profesional
        project = Project.objects.create(
            job=job,
            professional=professional_user,
            client=request.user,
            total=budget,
            status='PENDING'
        )
        
        # Creamos un hito inicial para que el chat y el timeline funcionen
        Milestone.objects.create(
            project=project, 
            title="Inicio del trabajo", 
            description="Acordado con el cliente.",
            amount=budget
        )
        
        messages.success(request, f'InvitaciÃ³n enviada a {professional_user.username}. Revisa tu Timeline.')
        return redirect('dashboard')
        
    return render(request, 'users/invite_professional.html', {'professional': professional_user})

from marketplace.models import TradeCategory

def edit_professional_profile(request):
    profile, _ = ProfessionalProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfessionalProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('my_profile')
    else:
        form = ProfessionalProfileForm(instance=profile)
    return render(request, 'users/edit_profile.html', {'form': form, 'title': 'Editar Perfil Profesional', 'profile': profile, 'view_categories': TradeCategory.objects.prefetch_related('specialties').all()})

def edit_client_profile(request):
    profile, _ = ClientProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ClientProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('my_client_profile')
    else:
        form = ClientProfileForm(instance=profile)
    return render(request, 'users/edit_profile.html', {'form': form, 'title': 'Editar Perfil de Cliente'})

