from django.db import migrations
import json

DATA_JSON = r'''{"Electricidad e instalaciones el\u00e9ctricas": ["Instalaciones residenciales", "Tableros y centros de carga", "Cableado e iluminaci\u00f3n", "Reparaciones el\u00e9ctricas", "Sistemas solares"], "Plomer\u00eda e instalaciones hidr\u00e1ulicas": ["Reparaci\u00f3n de fugas", "Tuber\u00edas", "Sanitarios y grifer\u00eda", "Bombas y presi\u00f3n", "Drenaje y desazolve"], "Construcci\u00f3n y alba\u00f1iler\u00eda": ["Muros y divisiones", "Aplanados", "Pisos y azulejos", "Impermeabilizaci\u00f3n", "Remodelaciones"], "Carpinter\u00eda y ebanister\u00eda": ["Muebles", "Puertas", "Cocinas integrales", "Closets", "Reparaci\u00f3n de mobiliario"], "Herrer\u00eda y estructuras met\u00e1licas": ["Soldadura", "Puertas y protecciones", "Barandales", "Escaleras", "Fabricaci\u00f3n personalizada"], "Refrigeraci\u00f3n y climatizaci\u00f3n": ["Minisplits", "Mantenimiento de A/C", "Refrigeradores", "Ventilaci\u00f3n"], "Pintura y acabados": ["Pintura residencial", "Texturizados", "Barnizado", "Acabados decorativos"], "Telecomunicaciones y seguridad": ["CCTV", "Cableado estructurado", "Redes LAN y Wi-Fi", "Control de acceso", "Alarmas"], "Mec\u00e1nica automotriz": ["Diagn\u00f3stico", "Mantenimiento preventivo", "Frenos y suspensi\u00f3n", "Electricidad automotriz"], "Mantenimiento industrial": ["Electromec\u00e1nica", "Motores y bombas", "Sistemas de control", "Maquinaria"], "Jardiner\u00eda y exteriores": ["Poda", "Jardiner\u00eda", "Riego", "Paisajismo"], "Limpieza y servicios generales": ["Limpieza residencial", "Limpieza comercial", "Limpieza profunda", "Post-obra"]}'''

def seed_trades(apps, schema_editor):
    TradeCategory = apps.get_model('marketplace', 'TradeCategory')
    TradeSpecialty = apps.get_model('marketplace', 'TradeSpecialty')
    if TradeCategory.objects.exists():
        return
    data = json.loads(DATA_JSON)
    for cat_name, specs in data.items():
        cat = TradeCategory.objects.create(name=cat_name)
        for sp in specs:
            TradeSpecialty.objects.create(category=cat, name=sp)

class Migration(migrations.Migration):
    dependencies = [
        ('marketplace', '0008_jobrequest_address_jobrequest_latitude_and_more'),
    ]
    operations = [
        migrations.RunPython(seed_trades, migrations.RunPython.noop),
    ]
