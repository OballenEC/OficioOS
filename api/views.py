import os
import json
import requests
from decimal import Decimal
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db import transaction
from standardwebhooks.webhooks import Webhook
from workspace.models import Milestone, PaymentTransaction
from marketplace.models import JobRequest, TradeCategory
from django.contrib.auth.models import User

@method_decorator(csrf_exempt, name='dispatch')
class PeyWebhookView(APIView):
    def post(self, request):
        webhook_id = request.headers.get('webhook-id')
        data = json.loads(request.body)
        
        # 1. Idempotencia: Verificar si ya procesamos este webhook exacto
        if webhook_id and PaymentTransaction.objects.filter(webhook_id=webhook_id).exists():
            return Response({'status': 'already_processed'}, status=200)

        if data.get('type') == 'codi.qr.payment_received':
            reference = data.get('numRef', '')
            tx_id = data.get('transactionId')
            amount = Decimal(str(data.get('amount', 0)))
            
            if reference.startswith('MIL-'):
                milestone_id = reference.split('-')[1]
                
                try:
                    with transaction.atomic():
                        milestone = Milestone.objects.select_for_update().get(id=milestone_id)
                        
                        # Validar que el monto sea exacto
                        if amount != milestone.amount:
                            return Response({'error': 'Monto incorrecto'}, status=400)

                        # Registrar transacción (esto evita duplicados por transaction_id)
                        PaymentTransaction.objects.create(
                            webhook_id=webhook_id,
                            transaction_id=tx_id,
                            milestone=milestone,
                            amount=amount
                        )

                        milestone.status = 'PAID'
                        milestone.save()
                        
                        project = milestone.project
                        if not project.milestones.exclude(status='PAID').exists():
                            project.status = 'PAID'
                            project.save()
                            
                        print(f"✅ Pago verificado: Hito {milestone_id} -> ${amount}")
                        return Response({'status': 'success'}, status=200)
                        
                except Exception as e:
                    # Si la transacción ya existía (mismo tx_id, diferente webhook_id)
                    return Response({'error': str(e)}, status=400)
                    
        return Response({'status': 'ignored'}, status=200)

@method_decorator(csrf_exempt, name='dispatch')
class WordPressJobCreateView(APIView):
    def post(self, request):
        api_key = request.headers.get('X-OficioOS-Key')
        if api_key != os.getenv('WORDPRESS_API_KEY', 'oficioos_secret_key_2026'):
            return Response({"error": "No autorizado"}, status=status.HTTP_401_UNAUTHORIZED)

        data = request.data
        idempotency_key = request.headers.get('X-Idempotency-Key')
        
        # 2. Idempotencia WordPress
        if idempotency_key:
            existing = JobRequest.objects.filter(idempotency_key=idempotency_key).first()
            if existing:
                return Response({"status": "success", "job_id": existing.id, "note": "Idempotent Retry"}, status=200)

        try:
            client, _ = User.objects.get_or_create(username='wordpress_client')
            job = JobRequest.objects.create(
                client=client,
                title=data.get('title', 'Solicitud desde WordPress'),
                description=data.get('description', ''),
                budget=data.get('budget', 0.00),
                location=data.get('location', 'CDMX'),
                category=TradeCategory.objects.first(),
                idempotency_key=idempotency_key,
                status='OPEN'
            )
            return Response({"status": "success", "job_id": job.id}, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)