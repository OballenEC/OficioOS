from marketplace.models import TradeSpecialty
from users.models import ProfessionalProfile
import re

def extract_skills(text):
    if not text:
        return []
    return [s.strip().lower() for s in re.split(r'[,;]', text) if s.strip()]

def get_matching_professionals(job):
    profiles = ProfessionalProfile.objects.all()
    scored_profiles = []
    
    for profile in profiles:
        score = 0
        overlap = []
        
        # 1. Coincidencia por Especialidad (Peso: 60 pts)
        has_specialty = job.specialty and job.specialty in profile.specialties.all()
        if has_specialty:
            score += 60
            overlap.append(f"Especialidad: {job.specialty.name}")
            
        # 2. Coincidencia por Habilidades (Peso: 40 pts max)
        job_skills = extract_skills(job.required_skills)
        pro_skills = extract_skills(profile.skills)
        skill_overlap = set(job_skills).intersection(set(pro_skills))
        has_skill_match = bool(skill_overlap)
        
        if job_skills and has_skill_match:
            score += int((len(skill_overlap) / len(job_skills)) * 40)
            overlap.extend(list(skill_overlap))
            
        # SOLO agregamos al profesional si tiene la especialidad o al menos una habilidad en común
        if has_specialty or has_skill_match:
            # La ubicación solo suma puntos si YA tiene match técnico
            if job.location and job.location.lower() == profile.location.lower():
                score += 10
                overlap.append(f"Ubicación: {profile.location}")
                
            scored_profiles.append({'profile': profile, 'score': min(score, 100), 'reasons': overlap})
            
    scored_profiles.sort(key=lambda x: x['score'], reverse=True)
    return scored_profiles