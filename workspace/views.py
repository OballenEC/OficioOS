from django.shortcuts import render, get_object_or_404, redirect
from .models import Project, Milestone, ProjectMessage
from marketplace.models import JobRequest, TradeCategory, TradeSpecialty
from users.models import ProfessionalProfile, Recommendation
from users.matching import extract_skills
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
import qrcode
import base64
from io import BytesIO
import json

@login_required(login_url='/users/login/')
def professional_dashboard(request):
    if request.method == 'POST':
        raw_text = request.POST.get('raw_text')
        client_name = request.POST.get('client_name', 'Cliente Demo')
        location = request.POST.get('location', 'CDMX')
        required_skills = request.POST.get('required_skills', '')
        category_id = request.POST.get('category')
        specialty_id = request.POST.get('specialty')
        
        category = TradeCategory.objects.get(id=category_id) if category_id else None
        specialty = TradeSpecialty.objects.get(id=specialty_id) if specialty_id else category.specialties.first() if category else None
        
        job = JobRequest.objects.create(
            title=f"Servicio de {specialty.name if specialty else 'Oficio'}" if specialty else f"Servicio para {client_name}",
            description=raw_text,
            budget=500.00,
            location=location,
            required_skills=required_skills,
            category=category,
            specialty=specialty,
            client=request.user
        )
        project = Project.objects.create(
            job=job, total=500.00, status='PENDING', professional=request.user, client=request.user
        )
        Milestone.objects.create(project=project, title="Anticipo / Materiales", amount=250.00)
        Milestone.objects.create(project=project, title="Entrega Final", amount=250.00)
        
        return redirect('dashboard')

    projects = Project.objects.filter(professional=request.user).order_by('-created_at')
    profile, _ = ProfessionalProfile.objects.get_or_create(user=request.user)
    
    my_skills = extract_skills(profile.skills)
    recommended_jobs = []
    for job in JobRequest.objects.filter(status='OPEN'):
        req_skills = extract_skills(job.required_skills)
        overlap = set(my_skills).intersection(set(req_skills))
        if overlap:
            job.match_score = int((len(overlap) / len(req_skills)) * 100)
            recommended_jobs.append(job)
    recommended_jobs.sort(key=lambda x: x.match_score, reverse=True)

    categories = TradeCategory.objects.all()
    specialties_json = {}
    for cat in categories:
        specialties_json[cat.id] = [{'id': s.id, 'name': s.name} for s in cat.specialties.all()]

    total_earned = Milestone.objects.filter(project__professional=request.user, status='PAID').aggregate(Sum('amount'))['amount__sum'] or 0
    total_pending = Milestone.objects.filter(project__professional=request.user, status='PENDING').aggregate(Sum('amount'))['amount__sum'] or 0

    return render(request, 'workspace/dashboard.html', {
        'projects': projects, 
        'profile': profile, 
        'recommended_jobs': recommended_jobs,
        'categories': categories,
        'specialties_json': json.dumps(specialties_json),
        'total_earned': total_earned,
        'total_pending': total_pending
    })

@login_required(login_url='/users/login/')
def client_dashboard(request):
    jobs = JobRequest.objects.filter(client=request.user).order_by('-created_at')
    return render(request, 'workspace/client_dashboard.html', {'jobs': jobs})

@login_required(login_url='/users/login/')
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    
    if request.method == 'POST':
        if 'message_content' in request.POST:
            content = request.POST.get('message_content')
            if content:
                ProjectMessage.objects.create(project=project, sender=request.user, content=content)
            return redirect('project_detail', project_id=project.id)
            
        if 'recommendation_comment' in request.POST:
            comment = request.POST.get('recommendation_comment')
            rating = request.POST.get('recommendation_rating', 5)
            Recommendation.objects.create(
                professional=project.professional.profile,
                client_name=request.user.username,
                comment=comment,
                rating=rating
            )
            return redirect('project_detail', project_id=project.id)

    return render(request, 'workspace/project_detail.html', {'project': project})

def complete_milestone(request, milestone_id):
    milestone = get_object_or_404(Milestone, id=milestone_id)
    
    if request.method == 'POST':
        milestone.evidence_notes = request.POST.get('evidence_notes', '')
        if 'evidence_image' in request.FILES:
            milestone.evidence_image = request.FILES['evidence_image']
        milestone.is_completed = True
        milestone.save()
        return redirect('dashboard')
        
    return render(request, 'workspace/add_evidence.html', {'milestone': milestone})

def client_payment_portal(request, milestone_id):
    milestone = get_object_or_404(Milestone, id=milestone_id)
    qr_image_base64 = None
    if milestone.status == 'PENDING':
        if not milestone.qr_string:
            milestone.qr_string = f'https://api.pey.mx/pay/MIL-{milestone.id}'
            milestone.save()
        try:
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(milestone.qr_string)
        try:
            mock_qr_string = f"https://api.pey.mx/pay/MIL-{milestone.id}"
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(mock_qr_string)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            buffered = BytesIO()
            img.save(buffered, format="PNG")
            qr_image_base64 = base64.b64encode(buffered.getvalue()).decode()
        except Exception as e:
            print(f"Error: {e}")
    return render(request, 'workspace/payment_portal.html', {'milestone': milestone, 'qr_image': qr_image_base64})
@login_required(login_url='/users/login/')
def messages_inbox(request):
    # Buscamos todos los proyectos donde el usuario es cliente o profesional
    from django.db.models import Q
    projects = Project.objects.filter(Q(client=request.user) | Q(professional=request.user)).distinct().order_by('-created_at')
    
    # Contamos los mensajes totales para el badge (simulado para la demo)
    total_messages = ProjectMessage.objects.filter(project__in=projects).count()
    
    return render(request, 'workspace/inbox.html', {
        'projects': projects,
        'total_messages': total_messages
    })
@login_required(login_url='/users/login/')
def project_ai_guide(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    ai_guide = {
        "fase_1": "PreparaciÃƒÂ³n y Materiales: Verificar el ÃƒÂ¡rea de trabajo y comprar insumos faltantes.",
        "fase_2": "EjecuciÃƒÂ³n TÃƒÂ©cnica: Realizar el trabajo principal asegurando la protecciÃƒÂ³n del mobiliario.",
        "fase_3": "Pruebas y Entrega: Validar funcionamiento con el cliente y limpiar el ÃƒÂ¡rea.",
        "riesgos": ["Falta de material en ferreterÃƒÂ­a local", "Retrasos por clima o trÃƒÂ¡fico", "Cambios de ÃƒÂºltima hora del cliente"],
        "consejo": "Toma fotografÃƒÂ­as del 'Antes' y 'DespuÃƒÂ©s' para subirlas como evidencia al sistema."
    }
    return render(request, 'workspace/ai_guide.html', {'project': project, 'guide': ai_guide})
def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')