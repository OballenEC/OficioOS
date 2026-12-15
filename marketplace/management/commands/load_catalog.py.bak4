from django.core.management.base import BaseCommand
from marketplace.models import TradeCategory, TradeSpecialty

class Command(BaseCommand):
    help = 'Carga el catálogo inicial de oficios y especialidades'

    def handle(self, *args, **kwargs):
        catalog = {
            "Electricidad e instalaciones eléctricas": ["Instalaciones residenciales", "Tableros y centros de carga", "Cableado e iluminación", "Reparaciones eléctricas", "Sistemas solares"],
            "Plomería e instalaciones hidráulicas": ["Reparación de fugas", "Tuberías", "Sanitarios y grifería", "Bombas y presión", "Drenaje y desazolve"],
            "Construcción y albañilería": ["Muros y divisiones", "Aplanados", "Pisos y azulejos", "Impermeabilización", "Remodelaciones"],
            "Carpintería y ebanistería": ["Muebles", "Puertas", "Cocinas integrales", "Closets", "Reparación de mobiliario"],
            "Herrería y estructuras metálicas": ["Soldadura", "Puertas y protecciones", "Barandales", "Escaleras", "Fabricación personalizada"],
            "Refrigeración y climatización": ["Minisplits", "Mantenimiento de A/C", "Refrigeradores", "Ventilación"],
            "Pintura y acabados": ["Pintura residencial", "Texturizados", "Barnizado", "Acabados decorativos"],
            "Telecomunicaciones y seguridad": ["CCTV", "Cableado estructurado", "Redes LAN y Wi-Fi", "Control de acceso", "Alarmas"],
            "Mecánica automotriz": ["Diagnóstico", "Mantenimiento preventivo", "Frenos y suspensión", "Electricidad automotriz"],
            "Mantenimiento industrial": ["Electromecánica", "Motores y bombas", "Sistemas de control", "Maquinaria"],
            "Jardinería y exteriores": ["Poda", "Jardinería", "Riego", "Paisajismo"],
            "Limpieza y servicios generales": ["Limpieza residencial", "Limpieza comercial", "Limpieza profunda", "Post-obra"]
        }

        for cat_name, specialties in catalog.items():
            category, created = TradeCategory.objects.get_or_create(name=cat_name)
            for spec_name in specialties:
                TradeSpecialty.objects.get_or_create(category=category, name=spec_name)

        self.stdout.write(self.style.SUCCESS("✅ Catálogo de oficios cargado sin duplicados."))
