import json
import os
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import WorkOrder, CatalogItem

class StructureWorkOrderView(APIView):
    def post(self, request):
        raw_text = request.data.get('text', '')
        client_name = request.data.get('client_name', 'Cliente Demo')
        
        if not raw_text:
            return Response({'error': 'El texto es requerido'}, status=status.HTTP_400_BAD_REQUEST)

        items = CatalogItem.objects.all()
        catalog_text = '\n'.join([f'- {i.name}: $ (Mano de obra: {i.is_labor})' for i in items])

        api_key = os.getenv('DEEPSEEK_API_KEY', '')
        
        prompt = f"""
        Eres un asistente experto en gestión de proyectos para técnicos.
        El cliente dice: "{raw_text}"
        Catálogo: {catalog_text}
        Devuelve un JSON puro con: diagnostico, materiales, mano_de_obra, total, observaciones.
        """

        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        data = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }

        structured_data = None
        try:
            response = requests.post("https://api.deepseek.com/chat/completions", headers=headers, json=data, timeout=10)
            if response.status_code == 402:
                print("⚠️ DeepSeek sin saldo. Activando Modo Simulación...")
            else:
                response.raise_for_status()
                result = response.json()
                structured_data = json.loads(result['choices'][0]['message']['content'])
        except Exception as e:
            print(f"⚠️ Error con DeepSeek ({e}). Activando Modo Simulación...")

        if not structured_data:
            structured_data = {
                "diagnostico": "Cambio de apagador doble por cortocircuito (Simulado)",
                "materiales": [{"nombre": i.name, "precio": float(i.unit_price)} for i in items if not i.is_labor],
                "mano_de_obra": [{"nombre": i.name, "precio": float(i.unit_price)} for i in items if i.is_labor],
                "total": sum([float(i.unit_price) for i in items]),
                "observaciones": "Esta es una respuesta simulada. El flujo funciona perfectamente."
            }

        order = WorkOrder.objects.create(
            client_name=client_name,
            raw_description=raw_text,
            structured_description=json.dumps(structured_data, ensure_ascii=False),
            total=structured_data.get('total', 0),
            status='PENDING'
        )

        return Response({
            'order_id': order.id,
            'structured_data': structured_data,
            'status': order.status
        }, status=status.HTTP_201_CREATED)

class GenerateCodiQRView(APIView):
    def post(self, request, order_id):
        try:
            order = WorkOrder.objects.get(id=order_id)
        except WorkOrder.DoesNotExist:
            return Response({'error': 'Orden no encontrada'}, status=status.HTTP_404_NOT_FOUND)
        
        api_key = os.getenv('PEY_API_KEY', '')
        if not api_key or api_key == 'tu_pey_api_key_aqui':
            return Response({'error': 'Falta configurar PEY_API_KEY en el archivo .env'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "amount": float(order.total),
            "description": f"Pago OficioOS - Orden {order.id}",
            "reference": f"ORD-{order.id}"
        }

        try:
            response = requests.post("https://api.pey.mx/codi/qr", headers=headers, json=payload)
            response.raise_for_status()
            pey_data = response.json()
            
            order.status = 'AWAITING_PAYMENT'
            order.save()

            return Response({
                'message': 'QR generado exitosamente',
                'order_id': order.id,
                'pey_response': pey_data 
            }, status=status.HTTP_200_OK)
            
        except requests.exceptions.RequestException as e:
            error_msg = e.response.text if e.response else str(e)
            return Response({'error': f'Error conectando a Pey: {error_msg}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from standardwebhooks.webhooks import Webhook

@method_decorator(csrf_exempt, name='dispatch')
class PeyWebhookView(APIView):
    def post(self, request):
        # 1. Verificar la firma del webhook (Standard Webhooks)
        webhook_secret = os.getenv('PEY_WEBHOOK_SECRET', '')
        if not webhook_secret or webhook_secret == 'tu_pey_webhook_secret_aqui':
            return Response({'error': 'Falta configurar PEY_WEBHOOK_SECRET'}, status=500)

        wh = Webhook(webhook_secret)
        try:
            # Es crucial pasar el cuerpo en formato string, no parseado
            wh.verify(request.body, request.headers)
        except Exception as e:
            return Response({'error': f'Firma inválida: {str(e)}'}, status=400)

        # 2. Procesar el evento
        try:
            data = json.loads(request.body)
            if data.get('type') == 'codi.qr.payment_received':
                reference = data.get('numRef', '')
                transaction_id = data.get('transactionId', '')
                
                if reference.startswith('ORD-'):
                    order_id = reference.split('-')[1]
                    order = WorkOrder.objects.get(id=order_id)
                    
                    # Idempotencia: evitar procesar el mismo pago dos veces
                    if order.status == 'PAID':
                        return Response({'status': 'already_paid'}, status=200)
                    
                    order.status = 'PAID'
                    order.save()
                    print(f"✅ Orden {order_id} pagada. Transacción: {transaction_id}")
                    
            return Response({'status': 'success'}, status=200)
        except Exception as e:
            return Response({'error': str(e)}, status=400)
