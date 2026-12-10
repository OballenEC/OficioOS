from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import ProfessionalProfile, ClientProfile, Credential, Recommendation
from marketplace.models import TradeCategory, TradeSpecialty
from workspace.models import Project, Milestone
from marketplace.models import JobRequest

class Command(BaseCommand):
    help = 'Enriquece el perfil de admin y clientes para la demo'

    def handle(self, *args, **kwargs):
        # 1. Enriquecer a ADMIN (Profesional)
        admin, _ = User.objects.get_or_create(username='admin')
        admin_profile, _ = ProfessionalProfile.objects.get_or_create(user=admin)
        
        admin_profile.bio = "Electricista industrial y residencial con más de 8 años de experiencia. Especializado en tableros de control, instalaciones de alta potencia y domótica. Comprometido con la seguridad y la puntualidad."
        admin_profile.location = "CDMX"
        admin_profile.experience_years = 8
        admin_profile.skills = "Tableros eléctricos, Domótica, PLC, Cableado estructurado, Mantenimiento preventivo"
        admin_profile.rating = 4.9
        admin_profile.save()

        # Asignar especialidades al admin
        cat_elect = TradeCategory.objects.filter(name__icontains="Electricidad").first()
        if cat_elect:
            specs = TradeSpecialty.objects.filter(category=cat_elect)[:2]
            admin_profile.specialties.set(specs)

        # Crear credenciales para admin
        Credential.objects.get_or_create(
            professional=admin_profile, 
            title="Certificación en Instalaciones Eléctricas (NOM-001-SEDE)",
            defaults={'institution': 'Secretaría del Trabajo y Previsión Social', 'status': 'VERIFIED'}
        )
        Credential.objects.get_or_create(
            professional=admin_profile, 
            title="Especialista en Tableros de Control",
            defaults={'institution': 'Siemens México', 'status': 'VERIFIED'}
        )
        
        # Crear recomendaciones para admin
        Recommendation.objects.get_or_create(
            professional=admin_profile, client_name="Constructora del Valle",
            defaults={'comment': "Excelente trabajo en la instalación eléctrica de nuestra obra. Muy profesional y limpio.", 'rating': 5}
        )
        Recommendation.objects.get_or_create(
            professional=admin_profile, client_name="Sra. Martha Gómez",
            defaults={'comment': "Llegó a tiempo, resolvió el cortocircuito y cobró exactamente lo acordado.", 'rating': 5}
        )

        # 2. Enriquecer a los CLIENTES
        clientes = User.objects.filter(username__startswith="cliente_")
        empresas = ["Constructora del Valle", "Inmobiliaria Roma", "Hogares Felices CDMX"]
        for i, cliente in enumerate(clientes):
            client_profile, _ = ClientProfile.objects.get_or_create(user=cliente)
            client_profile.company_name = empresas[i % len(empresas)]
            client_profile.bio = "Empresa dedicada a la gestión de propiedades residenciales y comerciales. Buscamos profesionales confiables para mantenimiento continuo."
            client_profile.location = "CDMX"
            client_profile.rating = 4.8
            client_profile.save()

        # 3. Asegurar que admin tenga un proyecto completado en el portafolio (para que no diga 0)
        job, _ = JobRequest.objects.get_or_create(
            title="Mantenimiento de Tablero Eléctrico (Completado)",
            defaults={'client': admin, 'description': "Mantenimiento preventivo a tablero principal.", 'budget': 2500.00, 'location': 'CDMX', 'status': 'COMPLETED'}
        )
        project, _ = Project.objects.get_or_create(
            job=job, defaults={'professional': admin, 'client': admin, 'total': 2500.00, 'status': 'PAID'}
        )
        
        self.stdout.write(self.style.SUCCESS("✅ Perfiles enriquecidos con datos profesionales coherentes."))