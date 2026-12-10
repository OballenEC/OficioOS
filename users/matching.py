from marketplace.models import TradeSpecialty
from users.models import ProfessionalProfile
import re

def extract_skills(text):
    if not text:
        return []
    return [s.strip().lower() for s in re.split(r'[,;]', text) if s.strip()]

def get_matching_professionals(job):
    """Algoritmo de matching avanzado que usa especialidades y habilidades."""
    profiles = ProfessionalProfile.objects.all()
    scored_profiles = []
    
    for profile in profiles:
        score = 0
        overlap = []
        
        # 1. Coincidencia por Especialidad (Peso alto: 50 pts)
        if job.specialty and job.specialty in profile.specialties.all():
            score += 50
            overlap.append(job.specialty.name)
            
        # 2. Coincidencia por Habilidades de texto (Peso: 40 pts max)
        job_skills = extract_skills(job.required_skills)
        pro_skills = extract_skills(profile.skills)
        if job_skills and pro_skills:
            skill_overlap = set(job_skills).intersection(set(pro_skills))
            if skill_overlap:
                score += int((len(skill_overlap) / len(job_skills)) * 40)
                overlap.extend(list(skill_overlap))
                
        # 3. Coincidencia por Ubicación (Peso: 10 pts)
        if job.location and job.location.lower() == profile.location.lower():
            score += 10
            overlap.append(f"Ubicación: {profile.location}")
            
        if score > 0:
            scored_profiles.append({
                'profile': profile,
                'score': min(score, 100), # Cap a 100%
                'reasons': overlap
            })
            
    scored_profiles.sort(key=lambda x: x['score'], reverse=True)
    return scored_profiles
