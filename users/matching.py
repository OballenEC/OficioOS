import re
from django.db.models import Q
from users.models import ProfessionalProfile

def extract_skills(text):
    """Extrae habilidades separadas por comas y las normaliza."""
    if not text:
        return []
    return [s.strip().lower() for s in re.split(r'[,;]', text) if s.strip()]

def get_matching_professionals(job):
    """Devuelve una lista de perfiles ordenados por coincidencia de habilidades."""
    required = extract_skills(job.required_skills)
    if not required:
        return ProfessionalProfile.objects.all()[:5]
    
    profiles = ProfessionalProfile.objects.all()
    scored_profiles = []
    
    for profile in profiles:
        pro_skills = extract_skills(profile.skills)
        overlap = set(required).intersection(set(pro_skills))
        score = len(overlap) / len(required) * 100 if required else 0
        scored_profiles.append((profile, score, list(overlap)))
    
    # Ordenar de mayor a menor puntuación
    scored_profiles.sort(key=lambda x: x[1], reverse=True)
    return scored_profiles
