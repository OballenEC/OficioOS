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
        
        # 1. Especialidad (Peso: 50%)
        if job.specialty and job.specialty in profile.specialties.all():
            score += 50
            overlap.append(f"Especialidad: {job.specialty.name}")
            
        # 2. Habilidades (Peso: 30% max)
        job_skills = extract_skills(job.required_skills)
        pro_skills = extract_skills(profile.skills)
        skill_overlap = set(job_skills).intersection(set(pro_skills))
        if job_skills and skill_overlap:
            score += int((len(skill_overlap) / len(job_skills)) * 30)
            overlap.extend(list(skill_overlap))
            
        # 3. Ubicación (Peso: 10%)
        if job.location and job.location.lower() == profile.location.lower():
            score += 10
            overlap.append(f"Ubicación: {profile.location}")
            
        # 4. Experiencia (Peso: 10%)
        if profile.experience_years >= 3:
            score += 10
            overlap.append(f"Experiencia: {profile.experience_years} años")
            
        # Solo mostramos perfiles con al menos una coincidencia técnica
        if score > 10: 
            scored_profiles.append({'profile': profile, 'score': min(score, 100), 'reasons': overlap})
            
    scored_profiles.sort(key=lambda x: x['score'], reverse=True)
    return scored_profiles