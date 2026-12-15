from django.shortcuts import render, get_object_or_404, redirect
from .models import ProfessionalProfile, ClientProfile, PortfolioItem, Credential
from .forms import ProfessionalProfileForm, ClientProfileForm, ClientRegistrationForm, ProfessionalRegistrationForm
from workspace.models import Project
from marketplace.models import JobRequest
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def professional_profile(request, user_id=None):
    if user_id:
        profile = get_object_or_404(ProfessionalProfile, user__id=user_id)
        is_owner = request.user.is_authenticated and profile.user_id == request.user.id
    else:
        profile = ProfessionalProfile.objects.filter(user=request.user).first() if request.user.is_authenticated else None
        if not profile and request.user.is_authenticated and hasattr(request.user, 'client_profile'):
            return redirect('my_client_profile')
        if not profile:
            profile = ProfessionalProfile.objects.first()
        is_owner = request.user.is_authenticated and profile is not None and profile.user_id == request.user.id
        if not profile:
            user, _ = User.objects.get_or_create(username='admin')
            profile = ProfessionalProfile.objects.create(user=user, bio="Electricista certificado.", location="CDMX", rating=4.9, skills="Electricidad, Plomería", experience_years=5)
    
    completed_projects = Project.objects.filter(professional=profile.user, status='PAID')
    credentials = profile.credentials.all()
    portfolio = profile.portfolio.all()
    recommendations = profile.recommendations.all()
    
    return render(request, 'users/professional_profile.html', {
        'profile': profile,
        'completed_projects': completed_projects,
        'credentials': credentials,
        'portfolio': portfolio,
        'recommendations': recommendations,
        'is_owner': is_owner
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
    return render(request, 'users/client_profile.html', {'profile': profile, 'posted_jobs': posted_jobs})

def talent_search(request):
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    category_id = request.GET.get('category', '')
    specialty_id = request.GET.get('specialty', '')
    
    profiles = ProfessionalProfile.objects.all()
    if query: profiles = profiles.filter(skills__icontains=query) | profiles.filter(user__username__icontains=query)
    if location: profiles = profiles.filter(location__icontains=location)
    if category_id: profiles = profiles.filter(specialties__category_id=category_id)
    if specialty_id: profiles = profiles.filter(specialties__id=specialty_id)
        
    from marketplace.models import TradeCategory
    import json
    categories = TradeCategory.objects.all()
    specialties_json = {}
    for cat in categories:
        specialties_json[cat.id] = [{'id': s.id, 'name': s.name} for s in cat.specialties.all()]

    return render(request, 'users/talent_search.html', {
        'profiles': profiles.distinct(), 'query': query, 'location_query': location,
        'category_query': category_id, 'specialty_query': specialty_id,
        'categories': categories, 'specialties_json': json.dumps(specialties_json)
    })

@login_required(login_url='/users/login/')
def invite_professional(request, user_id):
    professional_user = get_object_or_404(User, id=user_id)
    client_profile, _ = ClientProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        budget = request.POST.get('budget')
        
        job = JobRequest.objects.create(title=title, description=description, budget=budget, location=client_profile.location or 'CDMX', client=request.user, status='IN_PROGRESS')
        project = Project.objects.create(job=job, professional=professional_user, client=request.user, total=budget, status='PENDING')
        
        from workspace.models import Milestone
        Milestone.objects.create(project=project, title="Inicio del trabajo", description="Acordado con el cliente.", amount=budget)
        
        messages.success(request, f'Invitación enviada a {professional_user.username}. Revisa tu Timeline.')
        return redirect('dashboard')
    return render(request, 'users/invite_professional.html', {'professional': professional_user})

@login_required(login_url='/users/login/')
def edit_professional_profile(request):
    profile, _ = ProfessionalProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfessionalProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            from marketplace.models import TradeSpecialty
            sel = request.POST.getlist('specialties') or request.POST.getlist('specialties[]')
            if sel:
                profile.specialties.set(TradeSpecialty.objects.filter(id__in=sel))
            else:
                profile.specialties.clear()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('my_profile')
    else:
        form = ProfessionalProfileForm(instance=profile)
    
    from marketplace.models import TradeCategory
    return render(request, 'users/edit_profile.html', {
        'form': form, 'title': 'Editar Perfil Profesional', 'profile': profile,
        'view_categories': TradeCategory.objects.prefetch_related('specialties').all()
    })

@login_required(login_url='/users/login/')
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

@login_required(login_url='/users/login/')
def add_portfolio_item(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        profile = request.user.profile
        PortfolioItem.objects.create(professional=profile, title=title, description=description, image=request.FILES.get('image'))
    return redirect('my_profile')

@login_required(login_url='/users/login/')
def delete_portfolio_item(request, item_id):
    item = get_object_or_404(PortfolioItem, id=item_id, professional=request.user.profile)
    item.delete()
    return redirect('my_profile')

@login_required(login_url='/users/login/')
def add_credential(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        institution = request.POST.get('institution')
        profile = request.user.profile
        Credential.objects.create(professional=profile, title=title, institution=institution, status='VERIFIED', image=request.FILES.get('image'))
    return redirect('my_profile')
from django.shortcuts import render, redirect
from django.contrib.auth import login

def register_view(request, role='client'):
    if role == 'professional':
        Form = ProfessionalRegistrationForm
        template = 'users/register_professional.html'
    else:
        Form = ClientRegistrationForm
        template = 'users/register_client.html'

    if request.method == 'POST':
        form = Form(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get('email', '')
            user.first_name = form.cleaned_data.get('first_name', '')
            user.last_name = form.cleaned_data.get('last_name', '')
            user.save()

            if role == 'professional':
                profile, _ = ProfessionalProfile.objects.get_or_create(user=user)
                profile.location = form.cleaned_data.get('location', '')
                profile.save()
                specialty = form.cleaned_data.get('primary_specialty')
                if specialty:
                    profile.specialties.add(specialty)
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                return redirect('dashboard')
            else:
                client, _ = ClientProfile.objects.get_or_create(user=user)
                client.company_name = form.cleaned_data.get('company_name', '')
                client.location = form.cleaned_data.get('location', '')
                client.save()
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                return redirect('client_dashboard')
    else:
        form = Form()

    return render(request, template, {'form': form, 'role': role})