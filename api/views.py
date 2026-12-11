import json
import os
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from standardwebhooks.webhooks import Webhook
from workspace.models import Milestone, Project

@method_decorator(csrf_exempt, name='dispatch')
class PeyWebhookView(APIView):
    def post(self, request):
        webhook_secret = os.getenv('PEY_WEBHOOK_SECRET', 'whsec_test123')
        
        # Validación de firma (en producción real usar wh.verify)
        # Para el hackatón, procesamos el JSON directo
        try:
            data = json.loads(request.body)
            if data.get('type') == 'codi.qr.payment_received':
                reference = data.get('numRef', '') # Ej: MIL-2
                
                if reference.startswith('MIL-'):
                    milestone_id = reference.split('-')[1]
                    milestone = Milestone.objects.get(id=milestone_id)
                    
                    if milestone.status == 'PAID':
                        return Response({'status': 'already_paid'}, status=200)
                    
                    # Marcamos hito como pagado
                    milestone.status = 'PAID'
                    milestone.save()
                    
                    # Verificamos si todos los hitos del proyecto están pagados
                    project = milestone.project
                    if not project.milestones.exclude(status='PAID').exists():
                        project.status = 'PAID'
                        project.save()
                        print(f"✅ Proyecto {project.id} PAGADO COMPLETAMENTE.")
                    
                    print(f"✅ Hito {milestone_id} pagado vía Webhook.")
                    return Response({'status': 'success'}, status=200)
                    
            return Response({'status': 'ignored'}, status=200)
        except Exception as e:
            return Response({'error': str(e)}, status=400)
