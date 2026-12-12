from workspace.models import Project
from django.db.models import Q

def chat_context(request):
    if not request.user.is_authenticated:
        return {'chat_projects': []}
    
    # Obtener proyectos donde el usuario participa
    projects = Project.objects.filter(Q(client=request.user) | Q(professional=request.user)).distinct().order_by('-created_at')
    
    # Preparar datos para el offcanvas (último mensaje, nombre del contacto, etc.)
    chat_data = []
    for p in projects:
        last_msg = p.messages.order_by('-created_at').first()
        other_user = p.professional if p.client == request.user else p.client
        chat_data.append({
            'project_id': p.id,
            'title': p.job.title,
            'other_user': other_user.username if other_user else 'Usuario',
            'last_message': last_msg.content if last_msg else 'Inicia la conversación',
            'time': last_msg.created_at.strftime("%H:%M") if last_msg else '',
            'has_unread': True if not last_msg else False # Simulación de notificación
        })
    return {'chat_projects': chat_data}