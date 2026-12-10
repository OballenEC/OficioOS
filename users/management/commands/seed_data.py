import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import ProfessionalProfile, ClientProfile, Recommendation, Credential
from marketplace.models import JobRequest
from workspace.models import Project, Milestone
from faker import Faker

fake = Faker('es_MX')

class Command(BaseCommand):
    help = 'Poblar la base de datos con datos de prueba para el Hackatón'

    def handle(self, *args, **kwargs):
        self.stdout.write("Iniciando generación de datos...")
        
        skills_pool = ["Electricidad", "Plomería", "Carpintería", "Herrería", "Pintura", "Redes", "Aire Acondicionado", "Albañilería"]
        locations_pool = ["CDMX", "Edomex", "Guadalajara", "Monterrey", "Puebla"]

        # 1. Crear 10 Clientes
        for i in range(10):
            user = User.objects.create_user(username=f"cliente_{i}", password="password123")
            ClientProfile.objects.create(
                user=user,
                company_name=fake.company(),
                bio=fake.catch_phrase(),
                location=random.choice(locations_pool),
                rating=round(random.uniform(4.0, 5.0), 1)
            )

        # 2. Crear 20 Profesionales
        for i in range(20):
            user = User.objects.create_user(username=f"pro_{i}", password="password123")
            skills = ", ".join(random.sample(skills_pool, k=2))
            profile = ProfessionalProfile.objects.create(
                user=user,
                bio=fake.sentence(nb_words=15),
                location=random.choice(locations_pool),
                rating=round(random.uniform(3.5, 5.0), 1),
                experience_years=random.randint(1, 15),
                skills=skills
            )
            # Añadir certificaciones
            Credential.objects.create(
                professional=profile,
                title=f"Certificación en {skills.split(',')[0]}",
                institution="STPS México",
                status="VERIFIED"
            )
            # Añadir recomendaciones
            Recommendation.objects.create(
                professional=profile,
                client_name=fake.name(),
                comment=fake.sentence(nb_words=10),
                rating=5
            )

        self.stdout.write(self.style.SUCCESS("✅ 10 Clientes y 20 Profesionales creados."))

        # 3. Crear 15 Solicitudes de Trabajo (Marketplace)
        clients = User.objects.filter(username__startswith="cliente_")
        for i in range(15):
            JobRequest.objects.create(
                client=random.choice(clients),
                title=f"Reparación de {random.choice(skills_pool)} urgente",
                description=fake.text(max_nb_chars=200),
                budget=random.randint(500, 5000),
                location=random.choice(locations_pool),
                required_skills=", ".join(random.sample(skills_pool, k=1)),
                status='OPEN'
            )
            
        self.stdout.write(self.style.SUCCESS("✅ 15 Trabajos publicados en el Marketplace."))
        self.stdout.write(self.style.SUCCESS("🚀 ¡Base de datos poblada exitosamente!"))
