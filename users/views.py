from django.shortcuts import render, get_object_or_404, redirect
from .models import ProfessionalProfile, ClientProfile
from .forms import ProfessionalProfileForm, ClientProfileForm
from workspace.models import Project, Milestone
from marketplace.models import JobRequest
from django.contrib.auth.models import User
from django.contrib import messages

def professional_profile(request, user_id=None):
    if user_id:
        profile = get_object_or_404(ProfessionalProfile, user__id=user_id)
    else:
        profile = ProfessionalProfile.objects.filter(user=request.user).first() or ProfessionalProfile.objects.first()
        if not profile:
            user, _ = User.objects.get_or_create(username='admin')
            profile = ProfessionalProfile.objects.create(user=user, bio="Electricista certificado.", location="CDMX", rating=4.9, skills="Electricidad, Plomería", experience_years=5)
    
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
    # Filtros técnicos
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    min_rating = request.GET.get('rating', '')
    
    profiles = ProfessionalProfile.objects.all()
    
    if query:
        profiles = profiles.filter(skills__icontains=query) | profiles.filter(user__username__icontains=query)
    if location:
        profiles = profiles.filter(location__icontains=location)
    if min_rating:
        profiles = profiles.filter(rating__gte=min_rating)
        
    return render(request, 'users/talent_search.html', {
        'profiles': profiles, 
        'query': query,
        'location_query': location,
        'rating_query': min_rating
    })

def invite_professional(request, user_id):
    # Lógica para que un cliente invite directamente a un profesional
    professional_user = get_object_or_404(User, id=user_id)
    client_profile, _ = ClientProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        budget = request.POST.get('budget')
        
        # Creamos el JobRequest (ya asignado)
        job = JobRequest.objects.create(
            title=title,
            description=description,
            budget=budget,
            location=client_profile.location or 'CDMX',
            client=request.user,
            status='IN_PROGRESS'
        )
        
        # Creamos el Proyecto directamente para el profesional
        Project.objects.create(
            job=job,
            professional=professional_user,
            client=request.user,
            total=budget,
            status='PENDING'
        )
        Milestone.objects.create(project=job.project, title="Inicio del trabajo", description="Acordado con el cliente.")
        
        messages.success(request, f'Invitación enviada a {professional_user.username}.')
        return redirect('dashboard')
        
    return render(request, 'users/invite_professional.html', {'professional': professional_user})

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
    return render(request, 'users/edit_profile.html', {'form': form, 'title': 'Editar Perfil Profesional'})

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
