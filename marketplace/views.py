from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.db import transaction, IntegrityError
from .models import JobRequest, Proposal, TradeCategory, ProposalShareLink
from django.contrib.auth.models import User
from workspace.models import Project, Milestone
from users.matching import extract_skills
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def job_board(request):
    location_query = request.GET.get('location', 'CDMX')
    skill_query = request.GET.get('skill', '')
    radius_km = int(request.GET.get('radius', 50))
    
    locations = {'CDMX': (19.4326, -99.1332), 'Edomex': (19.2850, -99.6500), 'Guadalajara': (20.6597, -103.3496), 'Monterrey': (25.6866, -100.3161), 'Puebla': (19.0414, -98.2063)}
    center_coords = locations.get(location_query, locations['CDMX'])
    
    jobs = JobRequest.objects.filter(status='OPEN').order_by('-created_at')
    if skill_query:
        jobs = jobs.filter(required_skills__icontains=skill_query)
        
    filtered_jobs = []
    for job in jobs:
        job_coords = locations.get(job.location, locations['CDMX'])
        dist = calculate_distance(center_coords[0], center_coords[1], job_coords[0], job_coords[1])
        if dist <= radius_km:
            filtered_jobs.append({'job': job, 'distance': round(dist, 1), 'lat': job_coords[0], 'lng': job_coords[1]})
            
    # Recomendaciones Inteligentes
    suggested_jobs = []
    if not filtered_jobs and request.user.is_authenticated and hasattr(request.user, 'profile'):
        profile = request.user.profile
        my_specialties = profile.specialties.all()
        my_skills = extract_skills(profile.skills)
        
        all_jobs = JobRequest.objects.filter(status='OPEN').exclude(id__in=[j['job'].id for j in filtered_jobs])
        
        matched_jobs = []
        for job in all_jobs:
            score = 0
            if job.specialty and job.specialty in my_specialties:
                score += 50
            job_skills = extract_skills(job.required_skills)
            overlap = set(my_skills).intersection(set(job_skills))
            if job_skills and overlap:
                score += int((len(overlap) / len(job_skills)) * 30)
                
            if score > 0:
                matched_jobs.append(job)
                
        suggested_jobs = matched_jobs[:3]
        
    if not suggested_jobs:
        suggested_jobs = JobRequest.objects.filter(status='OPEN').order_by('-created_at')[:3]

    return render(request, 'marketplace/job_board.html', {
        'jobs_data': filtered_jobs, 
        'suggested_jobs': suggested_jobs,
        'location_query': location_query,
        'skill_query': skill_query,
        'radius_km': radius_km,
        'center_lat': center_coords[0],
        'center_lng': center_coords[1]
    })

def job_detail(request, job_id):
    job = get_object_or_404(JobRequest, id=job_id)
    proposals = job.proposals.all()
    
    if request.method == 'POST':
        # ValidaciÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â³n 1: Proyecto abierto
        if job.status != 'OPEN':
            messages.error(request, "Este proyecto ya no estÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â¡ disponible.")
            return redirect('job_detail', job_id=job.id)
            
        user = request.user if request.user.is_authenticated else User.objects.first()
        
        # ValidaciÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â³n 2: Anti-spam
        if Proposal.objects.filter(job=job, professional=user).exists():
            messages.warning(request, "Ya te has postulado a este proyecto anteriormente.")
            return redirect('job_detail', job_id=job.id)

        price = request.POST.get('price')
        time_est = request.POST.get('estimated_time')
        cover = request.POST.get('cover_letter', '')
        
        proposal = proposal = Proposal.objects.create(
            job=job, professional=user, price=price,
            estimated_time=time_est, cover_letter=cover, status='PENDING',
            attachment=request.FILES.get('attachment')
        )
        if 'portfolio' in request.POST:
            proposal.attached_portfolio.set(request.POST.getlist('portfolio'))
        if 'credentials' in request.POST:
            proposal.attached_credentials.set(request.POST.getlist('credentials'))
        messages.success(request, "ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â¡Propuesta enviada con ÃƒÆ’Ã†â€™Ãƒâ€šÃ‚Â©xito!")
        return redirect('job_detail', job_id=job.id)

    return render(request, 'marketplace/job_detail.html', {'job': job, 'proposals': proposals})

def accept_proposal(request, proposal_id):
    proposal = get_object_or_404(Proposal, id=proposal_id)
    
    # Validar que el usuario sea el cliente dueÃƒÂ±o del trabajo
    if request.user != proposal.job.client:
        messages.error(request, "No tienes permiso para aceptar esta propuesta.")
        return redirect('dashboard')

    # TransacciÃƒÂ³n atÃƒÂ³mica para evitar contratos duplicados
    with transaction.atomic():
        # Bloquear la fila para evitar condiciones de carrera
        proposal = Proposal.objects.select_for_update().get(id=proposal_id)
        
        if proposal.status == 'ACCEPTED':
            messages.warning(request, "Esta propuesta ya fue aceptada.")
            return redirect('project_detail', project_id=proposal.contract.project.id)

        proposal.status = 'ACCEPTED'
        proposal.save()
        
        job = proposal.job
        job.status = 'IN_PROGRESS'
        job.save()

        # Crear el Contrato inmutable
        contract = Contract.objects.create(
            proposal=proposal,
            client=job.client,
            professional=proposal.professional,
            agreed_price=proposal.price
        )
        
        # Crear el Proyecto en el Workspace
        project = Project.objects.create(
            job=job,
            professional=proposal.professional,
            client=job.client,
            total=proposal.price,
            status='PENDING'
        )
        
        # Crear el Hito Inicial
        Milestone.objects.create(project=project, title="Inicio del trabajo", description=f"Sede: {job.location}", amount=proposal.price)
        
        # Generar el enlace compartible (si no existe)
        ProposalShareLink.objects.get_or_create(proposal=proposal)

    messages.success(request, "Ã‚Â¡Propuesta aceptada y contrato generado con ÃƒÂ©xito!")
    return redirect('project_detail', project_id=project.id)

def view_shared_proposal(request, token):
    share_link = get_object_or_404(ProposalShareLink, token=token)
    
    if not share_link.is_valid:
        return render(request, 'marketplace/proposal_expired.html') # Necesitamos crear esta plantilla

    proposal = share_link.proposal
    return render(request, 'marketplace/proposal_public.html', {'proposal': proposal})

@login_required(login_url='/users/login/')
def edit_job_request(request, job_id):
    job = get_object_or_404(JobRequest, id=job_id)
    if request.user != job.client:
        return redirect('client_dashboard')
        
    if request.method == 'POST':
        job.title = request.POST.get('title', job.title)
        job.description = request.POST.get('description', job.description)
        job.budget = request.POST.get('budget', job.budget)
        job.location = request.POST.get('location', job.location)
        job.save()
        return redirect('client_dashboard')

    return render(request, 'marketplace/edit_job.html', {'job': job})