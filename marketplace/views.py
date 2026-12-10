from django.shortcuts import render, get_object_or_404, redirect
from .models import JobRequest, Proposal
from django.contrib.auth.models import User
from workspace.models import Project, Milestone

def job_board(request):
    # Solo mostramos trabajos que estén abiertos
    jobs = JobRequest.objects.filter(status='OPEN').order_by('-created_at')
    return render(request, 'marketplace/job_board.html', {'jobs': jobs})

def job_detail(request, job_id):
    job = get_object_or_404(JobRequest, id=job_id)
    proposals = job.proposals.all()
    
    if request.method == 'POST':
        # Lógica para postularse
        price = request.POST.get('price')
        time_est = request.POST.get('estimated_time')
        portfolio_ref = request.POST.get('portfolio_ref') # Aquí el profesional adjunta su experiencia
        
        # Creamos la propuesta
        Proposal.objects.create(
            job=job,
            professional=User.objects.first(), # Simulando usuario logueado
            price=price,
            estimated_time=time_est,
            status='PENDING'
        )
        return redirect('job_detail', job_id=job.id)

    return render(request, 'marketplace/job_detail.html', {'job': job, 'proposals': proposals})

def accept_proposal(request, proposal_id):
    proposal = get_object_or_404(Proposal, id=proposal_id)
    job = proposal.job
    
    # Al aceptar, cambiamos el estado del trabajo y creamos el Proyecto formal
    job.status = 'IN_PROGRESS'
    job.save()
    
    proposal.status = 'ACCEPTED'
    proposal.save()
    
    # Creamos el proyecto en el Workspace
    project = Project.objects.create(
        job=job,
        professional=proposal.professional,
        client=job.client,
        total=proposal.price,
        status='PENDING'
    )
    
    # Creamos un hito inicial
    Milestone.objects.create(project=project, title="Inicio del trabajo", description="Acordado con el cliente.")
    
    return redirect('dashboard')
