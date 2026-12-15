from django.shortcuts import render, get_object_or_404, redirect
from .models import Project, Milestone, ProjectMessage, PaymentTransaction
from marketplace.models import JobRequest, TradeCategory, TradeSpecialty, Proposal
from users.models import ProfessionalProfile, Recommendation
from users.permissions import professional_required, client_required
from users.matching import extract_skills
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from datetime import timedelta
from io import BytesIO
import qrcode
import base64
import json
import os
import requests

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')

@login_required(login_url='/users/login/')
@professional_required
def professional_dashboard(request):
    if request.method == 'POST':
        raw_text = request.POST.get('raw_text')
        client_name = request.POST.get('client_name', 'Cliente Demo')
        location = request.POST.get('location', 'CDMX')
        required_skills = request.POST.get('required_skills', '')
        category_id = request.POST.get('category')
        specialty_id = request.POST.get('specialty')
        
        category = TradeCategory.objects.get(id=category_id) if category_id else None
        specialty = TradeSpecialty.objects.get(id=specialty_id) if specialty_id else (category.specialties.first() if category else None)
        
        # IA REAL
        api_key = os.getenv('DEEPSEEK_API_KEY', '')
        dynamic_milestones = []
        total_budget = 500.00
        
        if api_key and raw_text:
            prompt = f"""
            Eres un experto en gestión de proyectos. El cliente dice: "{raw_text}"
            Genera un desglose de hitos (entre 2 y 4) para este trabajo.
            Devuelve SOLO un JSON con esta estructura:
            {{
                "milestones": [
                    {{"title": "Nombre del hito", "description": "Qué se hará", "amount": 150.00}},
                    {{"title": "Otro hito", "description": "Qué se hará", "amount": 350.00}}
                ],
                "total": 500.00
            }}
            No inventes precios exagerados, usa montos lógicos en pesos mexicanos.
            """
            try:
                headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
                data = {
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.2
                }
                response = requests.post("https://api.deepseek.com/chat/completions", headers=headers, json=data, timeout=10)
                if response.status_code == 200:
                    result = json.loads(response.json()['choices'][0]['message']['content'])
                    dynamic_milestones = result.get('milestones', [])
                    total_budget = result.get('total', 500.00)
                else:
                    print("Error en API DeepSeek:", response.text)
            except Exception as e:
                print("Error llamando a DeepSeek:", e)

        # Fallback
        if not dynamic_milestones:
            dynamic_milestones = [
                {"title": "Anticipo / Materiales", "description": "Compra de insumos", "amount": total_budget/2},
                {"title": "Entrega Final", "description": "Trabajo terminado", "amount": total_budget/2}
            ]

        job = JobRequest.objects.create(
            title=f"Servicio de {specialty.name if specialty else 'Oficio'}" if specialty else f"Servicio para {client_name}",
            description=raw_text,
            budget=total_budget,
            location=location,
            required_skills=required_skills,
            category=category,
            specialty=specialty,
            client=request.user
        )
        project = Project.objects.create(
            job=job, total=total_budget, status='PENDING', professional=request.user, client=request.user
        )
        
        for m in dynamic_milestones:
            Milestone.objects.create(
                project=project, 
                title=m.get('title', 'Hito'), 
                description=m.get('description', ''),
                amount=m.get('amount', 0.00)
            )
        
        return redirect('dashboard')

    # LÓGICA GET (Aquí ya funciona json)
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

    # Lógica para las pestañas de propuestas
    active_proposals = Proposal.objects.filter(professional=request.user, status='PENDING')
    invited_proposals = Proposal.objects.filter(professional=request.user, status='INVITED') # Simulado
    archived_proposals = Proposal.objects.filter(professional=request.user, status__in=['REJECTED', 'ACCEPTED'])

    return render(request, 'workspace/dashboard.html', {
        'projects': projects, 
        'profile': profile, 
        'recommended_jobs': recommended_jobs,
        'categories': categories,
        'specialties_json': json.dumps(specialties_json),
        'total_earned': total_earned,
        'total_pending': total_pending,
        'active_proposals': active_proposals,
        'invited_proposals': invited_proposals,
        'archived_proposals': archived_proposals
    })

@login_required(login_url='/users/login/')
@client_required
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

    # Generar Historial de Actividad (Clase A, cero riesgo de BD)
    historial = []
    historial.append({'fecha': project.created_at, 'evento': 'Proyecto Creado', 'icono': 'bi-folder-plus text-primary'})
    
    if hasattr(project.job, 'proposals'):
        for prop in project.job.proposals.all():
            historial.append({'fecha': prop.created_at, 'evento': f'Propuesta de {prop.professional.username}', 'icono': 'bi-file-earmark-text text-info'})
            
    if hasattr(project.job, 'proposal') and hasattr(project.job.proposal, 'contract'):
        historial.append({'fecha': project.job.proposal.contract.accepted_at, 'evento': 'Contrato Aceptado', 'icono': 'bi-file-earmark-check text-success'})

    for m in project.milestones.all():
        historial.append({'fecha': m.created_at, 'evento': f'Hito Creado: {m.title}', 'icono': 'bi-flag text-secondary'})
        if m.is_completed:
            historial.append({'fecha': m.created_at + timedelta(days=1), 'evento': f'Evidencia subida: {m.title}', 'icono': 'bi-camera text-warning'})
            
    for tx in PaymentTransaction.objects.filter(milestone__project=project):
        historial.append({'fecha': tx.created_at, 'evento': f'Pago Confirmado: ${tx.amount}', 'icono': 'bi-cash-coin text-success'})

    # Ordenar por fecha descendente (lo más reciente primero)
    historial.sort(key=lambda x: x['fecha'], reverse=True)

    return render(request, 'workspace/project_detail.html', {'project': project, 'historial': historial})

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
    error_msg = None

    if milestone.status == 'PENDING':
        if not milestone.qr_string or milestone.qr_string.startswith('https://api.pey.mx/pay/'):
            api_key = os.getenv('PEY_API_KEY', '')
            if api_key:
                try:
                    r = requests.post(
                        'https://api.pey.mx/codi/qr',
                        headers={'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json'},
                        json={
                            'amount': float(milestone.amount),
                            'description': milestone.title,
                            'reference': 'MIL-' + str(milestone.id),
                        },
                        timeout=15
                    )
                    if r.status_code in (200, 201):
                        data = r.json()
                        qr_raw = data.get('qrString') or data.get('qr_string') or ''
                        if qr_raw:
                            milestone.qr_string = qr_raw
                            milestone.save()
                    else:
                        error_msg = 'Pey ' + str(r.status_code) + ': ' + r.text[:200]
                except Exception as e:
                    error_msg = 'Pey error: ' + str(e)

            if not milestone.qr_string:
                milestone.qr_string = 'https://api.pey.mx/pay/MIL-' + str(milestone.id)
                milestone.save()

        try:
            qr = qrcode.QRCode(versión=1, box_size=10, border=5)
            qr.add_data(milestone.qr_string)
            qr.make(fit=True)
            img = qr.make_image(fill_color='black', back_color='white')
            buffered = BytesIO()
            img.save(buffered, format='PNG')
            qr_image_base64 = base64.b64encode(buffered.getvalue()).decode()
        except Exception as e:
            print('Error generando QR: ' + str(e))

    return render(request, 'workspace/payment_portal.html', {
        'milestone': milestone,
        'qr_image': qr_image_base64,
        'qr_image_base64': qr_image_base64,
        'error_msg': error_msg
    })

@login_required(login_url='/users/login/')
def project_ai_guide(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    ai_guide = {
        "fase_1": "Preparación y Materiales: Verificar el área de trabajo y comprar insumos faltantes.",
        "fase_2": "Ejecución Técnica: Realizar el trabajo principal asegurando la protección del mobiliario.",
        "fase_3": "Pruebas y Entrega: Validar funcionamiento con el cliente y limpiar el área.",
        "riesgos": ["Falta de material en ferretería local", "Retrasos por clima o tráfico", "Cambios de última hora del cliente"],
        "consejo": "Toma fotografías del 'Antes' y 'Después' para subirlas como evidencia al sistema."
    }
    return render(request, 'workspace/ai_guide.html', {'project': project, 'guide': ai_guide})

@login_required(login_url='/users/login/')
def messages_inbox(request):
    projects = Project.objects.filter(Q(client=request.user) | Q(professional=request.user)).distinct().order_by('-created_at')
    for p in projects:
        p.last_message = p.messages.order_by('-created_at').first()
    return render(request, 'workspace/inbox.html', {'projects': projects, 'total_messages': 0})
def how_it_works(request):
    return render(request, 'workspace/how_it_works.html')

from django.http import JsonResponse

def milestone_status_api(request, milestone_id):
    from .models import Milestone
    m = Milestone.objects.filter(id=milestone_id).first()
    if not m:
        return JsonResponse({'error': 'not found'}, status=404)
    return JsonResponse({
        'id': m.id,
        'status': m.status,
        'is_paid': m.status == 'PAID',
        'amount': float(m.amount)
    })
    return JsonResponse({'id': m.id, 'status': m.status, 'is_paid': m.status == 'PAID', 'amount': float(m.amount)})

