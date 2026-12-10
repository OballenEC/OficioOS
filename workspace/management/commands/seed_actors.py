from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import ProfessionalProfile, ClientProfile
from marketplace.models import JobRequest, Proposal, TradeCategory, TradeSpecialty
from workspace.models import Project, Milestone, ProjectMessage

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        self.stdout.write("Creando actores de demostración...")
        
        # 1. Crear al CLIENTE
        cliente_user, _ = User.objects.get_or_create(username='cliente_demo')
        cliente_user.set_password('password123')
        cliente_user.save()
        client_prof, _ = ClientProfile.objects.get_or_create(user=cliente_user)
        client_prof.company_name = "Constructora del Valle"
        client_prof.bio = "Buscando profesionales para proyectos residenciales de alta gama."
        client_prof.location = "CDMX"
        client_prof.save()

        # 2. Crear al PROFESIONAL
        pro_user, _ = User.objects.get_or_create(username='pro_demo')
        pro_user.set_password('password123')
        pro_user.save()
        pro_prof, _ = ProfessionalProfile.objects.get_or_create(user=pro_user)
        pro_prof.bio = "Maestro electricista con 15 años de experiencia en instalaciones residenciales e industriales."
        pro_prof.skills = "Cableado, Tableros, Domótica"
        pro_prof.location = "CDMX"
        pro_prof.experience_years = 15
        pro_prof.save()
        
        # Asignar especialidad
        cat = TradeCategory.objects.filter(name__icontains="Electricidad").first()
        if cat:
            pro_prof.specialties.set(TradeSpecialty.objects.filter(category=cat)[:2])

        # 3. Crear un trabajo para el CLIENTE
        job, _ = JobRequest.objects.get_or_create(
            client=cliente_user,
            title="Mantenimiento de Tablero en Residencial",
            defaults={
                'description': "Se requiere revisión y mantenimiento preventivo del tablero principal de una casa de 2 pisos. Hay fluctuaciones de voltaje.",
                'budget': 3500.00,
                'location': "CDMX",
                'category': cat,
                'status': 'OPEN'
            }
        )

        # 4. Crear el Proyecto (Simulando que el profesional ya fue contratado)
        project, _ = Project.objects.get_or_create(
            job=job,
            defaults={'professional': pro_user, 'client': cliente_user, 'total': 3500.00, 'status': 'PENDING'}
        )
        
        # 5. Crear Hitos
        Milestone.objects.get_or_create(project=project, title="Anticipo y Materiales", defaults={'amount': 1500.00})
        Milestone.objects.get_or_create(project=project, title="Entrega Final y Pruebas", defaults={'amount': 2000.00})

        # 6. Crear mensajes en el Chat entre ellos
        ProjectMessage.objects.get_or_create(project=project, sender=cliente_user, content="Hola, ¿cuándo podrías pasar a revisar el tablero?")
        ProjectMessage.objects.get_or_create(project=project, sender=pro_user, content="Buenas tardes, puedo ir mañana a primera hora. Llevaré mi equipo de medición.")

        self.stdout.write(self.style.SUCCESS("✅ Actores (Cliente y Pro) creados exitosamente con contraseñas: 'password123'."))