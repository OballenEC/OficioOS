from django.shortcuts import render, get_object_or_404, redirect
from .models import JobRequest, Proposal
from django.contrib.auth.models import User
from workspace.models import Project, Milestone
from users.matching import get_matching_professionals
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Radio de la Tierra en km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def job_board(request):
    location_query = request.GET.get('location', 'CDMX')
    skill_query = request.GET.get('skill', '')
    radius_km = int(request.GET.get('radius', 30)) # Por defecto 30km
    
    locations = {
        'CDMX': (19.4326, -99.1332),
        'Edomex': (19.2850, -99.6500),
        'Guadalajara': (20.6597, -103.3496),
        'Monterrey': (25.6866, -100.3161),
        'Puebla': (19.0414, -98.2063)
    }
    
    center_coords = locations.get(location_query, locations['CDMX'])
    
    jobs = JobRequest.objects.filter(status='OPEN').order_by('-created_at')
    if skill_query:
        jobs = jobs.filter(required_skills__icontains=skill_query)
        
    filtered_jobs = []
    for job in jobs:
        job_coords = locations.get(job.location, locations['CDMX'])
        dist = calculate_distance(center_coords[0], center_coords[1], job_coords[0], job_coords[1])
        if dist <= radius_km:
            filtered_jobs.append({
                'job': job,
                'distance': round(dist, 1),
                'lat': job_coords[0],
                'lng': job_coords[1]
            })
            
    return render(request, 'marketplace/job_board.html', {
        'jobs_data': filtered_jobs, 
        'location_query': location_query,
        'skill_query': skill_query,
        'radius_km': radius_km,
        'center_lat': center_coords[0],
        'center_lng': center_coords[1]
    })

def job_detail(request, job_id):
    job = get_object_or_404(JobRequest, id=job_id)
    proposals = job.proposals.all()
    matching_pros = get_matching_professionals(job)
    
    if request.method == 'POST':
        price = request.POST.get('price')
        time_est = request.POST.get('estimated_time')
        
        Proposal.objects.create(
            job=job,
            professional=User.objects.first(),
            price=price,
            estimated_time=time_est,
            status='PENDING'
        )
        return redirect('job_detail', job_id=job.id)

    return render(request, 'marketplace/job_detail.html', {
        'job': job, 
        'proposals': proposals,
        'matching_pros': matching_pros
    })

def accept_proposal(request, proposal_id):
    proposal = get_object_or_404(Proposal, id=proposal_id)
    job = proposal.job
    
    job.status = 'IN_PROGRESS'
    job.save()
    proposal.status = 'ACCEPTED'
    proposal.save()
    
    project = Project.objects.create(
        job=job,
        professional=proposal.professional,
        client=job.client,
        total=proposal.price,
        status='PENDING',
        skills_used=job.required_skills
    )
    Milestone.objects.create(project=project, title="Inicio del trabajo", description=f"Sede: {job.location}")
    
    return redirect('dashboard')
