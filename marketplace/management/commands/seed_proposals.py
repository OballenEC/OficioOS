from django.core.management.base import BaseCommand
from workspace.models import Project
from marketplace.models import Proposal, ProposalShareLink
from django.contrib.auth.models import User

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        admin = User.objects.get(username='admin')
        count = 0
        for project in Project.objects.all():
            if not project.job.proposals.exists():
                Proposal.objects.create(
                    job=project.job,
                    professional=project.professional or admin,
                    price=project.total,
                    estimated_time="2 semanas",
                    cover_letter="Propuesta generada automáticamente para pruebas de uniformidad.",
                    status='PENDING'
                )
                count += 1
            
            # Asegurar que cada propuesta tenga su enlace compartible
            proposal = project.job.proposals.first()
            if proposal and not hasattr(proposal, 'share_link'):
                ProposalShareLink.objects.create(proposal=proposal)
                
        self.stdout.write(self.style.SUCCESS(f"✅ {count} propuestas generadas. Todos los proyectos tienen enlace."))