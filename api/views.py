import os
import json
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from standardwebhooks.webhooks import Webhook
from workspace.models import Milestone, Project
from marketplace.models import JobRequest, TradeCategory
from django.contrib.auth.models import User

@method_decorator(csrf_exempt, name='dispatch')
class PeyWebhookView(APIView):
    def post(self, request):
        webhook_secret = os.getenv('PEY_WEBHOOK_SECRET', 'whsec_test123')
        
        try:
            data = json.loads(request.body)
            if data.get('type') == 'codi.qr.payment_received':
                reference = data.get('numRef', '')
                
                if reference.startswith('MIL-'):
                    milestone_id = reference.split('-')[1]
                    milestone = Milestone.objects.get(id=milestone_id)
                    
                    if milestone.status == 'PAID':
                        return Response({'status': 'already_paid'}, status=200)
                    
                    milestone.status = 'PAID'
                    milestone.save()
                    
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

@method_decorator(csrf_exempt, name='dispatch')
class WordPressJobCreateView(APIView):
    def post(self, request):
        api_key = request.headers.get('X-OficioOS-Key')
        if api_key != os.getenv('WORDPRESS_API_KEY', 'oficioos_secret_key_2026'):
            return Response({"error": "No autorizado"}, status=status.HTTP_401_UNAUTHORIZED)

        data = request.data
        try:
            client, _ = User.objects.get_or_create(username='wordpress_client')
            
            job = JobRequest.objects.create(
                client=client,
                title=data.get('title', 'Solicitud desde WordPress'),
                description=data.get('description', ''),
                budget=data.get('budget', 0.00),
                location=data.get('location', 'CDMX'),
                category=TradeCategory.objects.first(),
                status='OPEN'
            )
            return Response({"status": "success", "job_id": job.id}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)