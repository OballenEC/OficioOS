from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from marketplace.models import JobRequest, Proposal, TradeCategory
from workspace.models import Project

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        admin = User.objects.get(username='admin')
        pro0, _ = User.objects.get_or_create(username='pro_0')
        pro1, _ = User.objects.get_or_create(username='pro_1')
        
        job, _ = JobRequest.objects.get_or_create(
            client=admin,
            title="Instalación de Aire Acondicionado en Oficina",
            defaults={
                'description': "Necesito instalar 2 minisplits de 1.5 toneladas en una oficina de 40m2. El lugar ya tiene la preparación eléctrica.",
                'budget': 4500.00,
                'location': "CDMX",
                'category': TradeCategory.objects.filter(name__icontains="Climatización").first(),
                'status': 'OPEN'
            }
        )

        Proposal.objects.get_or_create(
            job=job, professional=pro0, defaults={'price': 4200.00, 'estimated_time': "2 días", 'cover_letter': "Hola, tengo 10 años de experiencia instalando minisplits.", 'status': 'PENDING'}
        )
        Proposal.objects.get_or_create(
            job=job, professional=pro1, defaults={'price': 4800.00, 'estimated_time': "1 día", 'cover_letter': "Buenas tardes, soy técnico certificado en refrigeración.", 'status': 'PENDING'}
        )
        
        self.stdout.write(self.style.SUCCESS("✅ Trabajo y propuestas creadas."))