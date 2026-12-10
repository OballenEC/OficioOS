from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import ProfessionalProfile
from marketplace.models import JobRequest, TradeCategory
from workspace.models import Project, Milestone
from django.utils import timezone
import datetime

class Command(BaseCommand):
    help = 'Genera un proyecto con hitos mixtos para la demo'

    def handle(self, *args, **kwargs):
        admin = User.objects.get(username='admin')
        cliente = User.objects.filter(username__startswith='cliente_').first()
        
        # Limpiar proyectos viejos para no confundir
        Project.objects.all().delete()
        JobRequest.objects.all().delete()
        
        # Crear el JobRequest
        job = JobRequest.objects.create(
            client=cliente,
            title="Remodelación de Cocina Integral",
            description="Cambio de muebles, instalación de nueva tarja y revisión de instalación eléctrica para nuevos electrodomésticos.",
            budget=15000.00,
            location="CDMX",
            category=TradeCategory.objects.filter(name__icontains="Carpintería").first(),
            status='IN_PROGRESS'
        )
        
        # Crear el Proyecto
        project = Project.objects.create(
            job=job,
            professional=admin,
            client=cliente,
            total=15000.00,
            status='PENDING'
        )
        
        # Hito 1: Pagado y Completado
        m1 = Milestone.objects.create(
            project=project,
            title="Demolición y Preparación",
            description="Retiro de muebles viejos y preparación del área.",
            amount=3000.00,
            is_completed=True,
            status='PAID',
            evidence_notes="Se retiraron los muebles y se limpió el área. Todo listo para empezar.",
            evidence_image_url="https://images.unsplash.com/photo-1584622650111-993a426fbf0a?ixlib=rb-1.2.1&auto=format&fit=crop&w=500&q=60"
        )
        
        # Hito 2: Completado, esperando pago
        m2 = Milestone.objects.create(
            project=project,
            title="Fabricación e Instalación de Muebles",
            description="Muebles de madera de encino y herrajes de acero.",
            amount=8000.00,
            is_completed=True,
            status='PENDING',
            evidence_notes="Muebles instalados y nivelados. Se adjunta foto del acabado.",
            evidence_image_url="https://images.unsplash.com/photo-1556911220-e15b29be8c8f?ixlib=rb-1.2.1&auto=format&fit=crop&w=500&q=60"
        )
        
        # Hito 3: Pendiente
        m3 = Milestone.objects.create(
            project=project,
            title="Instalación de Tarja y Conexiones",
            description="Conexión de agua y drenaje.",
            amount=4000.00,
            is_completed=False,
            status='PENDING'
        )

        self.stdout.write(self.style.SUCCESS("✅ Proyecto de Ensueño creado con Hitos mixtos."))