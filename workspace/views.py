from django.shortcuts import render, get_object_or_404, redirect
from .models import Project, Milestone
from marketplace.models import JobRequest
from users.models import ProfessionalProfile
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
import qrcode
import base64
from io import BytesIO

@login_required(login_url='/admin/login/')
def professional_dashboard(request):
    if request.method == 'POST':
        raw_text = request.POST.get('raw_text')
        client_name = request.POST.get('client_name', 'Cliente Demo')
        location = request.POST.get('location', 'CDMX')
        
        job = JobRequest.objects.create(
            title=f"Servicio para {client_name}",
            description=raw_text,
            budget=500.00,
            location=location,
            client=request.user # Asignamos al usuario logueado como cliente
        )
        project = Project.objects.create(
            job=job,
            total=500.00,
            status='PENDING',
            professional=request.user,
            client=request.user
        )
        Milestone.objects.create(project=project, title="Diagnóstico y Materiales", description="Revisión inicial.")
        Milestone.objects.create(project=project, title="Ejecución del trabajo", description="Instalación.")
        
        return redirect('dashboard')

    # Filtrar proyectos solo del usuario logueado
    projects = Project.objects.filter(professional=request.user).order_by('-created_at') | Project.objects.all()[:1] # Fallback para demo
    projects = list(set(projects)) # Eliminar duplicados
    
    profile, created = ProfessionalProfile.objects.get_or_create(user=request.user)
    
    return render(request, 'workspace/dashboard.html', {
        'projects': projects,
        'profile': profile
    })

def complete_milestone(request, milestone_id):
    milestone = get_object_or_404(Milestone, id=milestone_id)
    milestone.is_completed = True
    milestone.save()
    return redirect('dashboard')

def client_payment_portal(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    qr_image_base64 = None
    if project.status == 'PENDING':
        try:
            mock_qr_string = f"https://api.pey.mx/pay/ORD-{project.id}"
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(mock_qr_string)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            buffered = BytesIO()
            img.save(buffered, format="PNG")
            qr_image_base64 = base64.b64encode(buffered.getvalue()).decode()
        except Exception as e:
            print(f"Error generando QR: {e}")

    return render(request, 'workspace/payment_portal.html', {'project': project, 'qr_image': qr_image_base64})
