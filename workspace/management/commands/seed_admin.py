from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from workspace.models import Project, Milestone
from marketplace.models import JobRequest

class Command(BaseCommand):
    help = 'Crea un proyecto de demo para el usuario admin'

    def handle(self, *args, **kwargs):
        admin_user, _ = User.objects.get_or_create(username='admin')
        job, _ = JobRequest.objects.get_or_create(
            title="Instalación Eléctrica Residencial",
            defaults={
                'client': admin_user,
                'description': "Se requiere cambio de cableado en sala y comedor.",
                'budget': 1500.00,
                'location': 'CDMX',
                'status': 'IN_PROGRESS'
            }
        )
        project, _ = Project.objects.get_or_create(
            job=job,
            defaults={'professional': admin_user, 'client': admin_user, 'total': 1500.00, 'status': 'PENDING'}
        )
        Milestone.objects.get_or_create(project=project, title="Anticipo", amount=750.00, defaults={'status': 'PAID', 'is_completed': True})
        Milestone.objects.get_or_create(project=project, title="Entrega Final", amount=750.00, defaults={'status': 'PENDING', 'is_completed': False})
        self.stdout.write(self.style.SUCCESS("✅ Proyecto de demo para admin creado exitosamente."))