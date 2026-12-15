from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import ProfessionalProfile, ClientProfile
from marketplace.models import JobRequest, TradeCategory, TradeSpecialty
from workspace.models import Project

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        self.stdout.write("Limpiando datos...")
        Project.objects.all().delete()
        JobRequest.objects.all().delete()
        
        clientes = []
        for i in range(1, 4):
            user, _ = User.objects.get_or_create(username=f"cliente_{i}")
            ClientProfile.objects.get_or_create(user=user, defaults={'location': 'CDMX'})
            clientes.append(user)

        skills_data = [
            ("Electricista_Pro", "Electricidad", "Cableado, Tableros, Cortocircuitos"),
            ("Plomero_Express", "Plomería", "Fugas, Tuberías, Destapes"),
            ("Carpintero_Maestro", "Carpintería", "Muebles, Puertas, Closets")
        ]
        
        for username, cat_name, skills in skills_data:
            user, _ = User.objects.get_or_create(username=username)
            profile, _ = ProfessionalProfile.objects.get_or_create(user=user, defaults={'skills': skills, 'location': 'CDMX'})
            spec = TradeSpecialty.objects.filter(category__name__icontains=cat_name).first()
            if spec:
                profile.specialties.set([spec])

        ofertas = [
            ("Electricidad e instalaciones eléctricas", "Reparación de cortocircuito", "Se me botó el switch de la casa y huelo a quemado. Necesito revisión del tablero.", "Tableros, Electricidad"),
            ("Plomería e instalaciones hidráulicas", "Fuga de agua en lavabo", "Hay una fuga constante debajo del lavabo de la cocina.", "Fugas, Tuberías"),
            ("Carpintería y ebanistería", "Ajuste de puerta de clóset", "La puerta de mi clóset no cierra bien. Necesito que la reparen.", "Puertas, Closets")
        ]

        for cat_name, title, desc, skills in ofertas:
            category = TradeCategory.objects.get(name=cat_name)
            JobRequest.objects.create(
                client=clientes[0], title=title, description=desc, budget=1500.00,
                location="CDMX", category=category, specialty=category.specialties.first(),
                required_skills=skills, status='OPEN'
            )
        self.stdout.write(self.style.SUCCESS("✅ Datos coherentes inyectados."))