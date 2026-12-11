from django.core.management.base import BaseCommand
from workspace.models import Project
from marketplace.models import Proposal, ProposalShareLink
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Genera propuestas y enlaces para proyectos existentes (Demo)'

    def handle(self, *args, **kwargs):
        admin = User.objects.get(username='admin')
        
        for project in Project.objects.all():
            # Si el proyecto no tiene propuestas, creamos una ficticia para el enlace
            if not project.job.proposals.exists():
                proposal = Proposal.objects.create(
                    job=project.job,
                    professional=project.professional or admin,
                    price=project.total,
                    estimated_time="3 semanas",
                    cover_letter="Propuesta estructurada para el proyecto de remodelación.",
                    status='PENDING'
                )
            else:
                proposal = project.job.proposals.first()

            # Nos aseguramos de que tenga un enlace compartible
            share_link, created = ProposalShareLink.objects.get_or_create(proposal=proposal)
            if created:
                print(f"✅ Enlace creado para: {project.job.title}")
                
        self.stdout.write(self.style.SUCCESS("✅ Todos los proyectos tienen enlace compartible."))