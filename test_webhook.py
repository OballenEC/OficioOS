import os
import json
import datetime
import requests
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from workspace.models import Milestone
from standardwebhooks.webhooks import Webhook

# 1. Obtener el primer hito pendiente
milestone = Milestone.objects.filter(status='PENDING').first()
if not milestone:
    print("❌ No hay hitos pendientes. Crea un proyecto primero.")
    exit()

print(f"🎯 Hito encontrado: ID={milestone.id}, Título={milestone.title}, Monto=${milestone.amount}")

# 2. Generar la firma criptográfica (usando el secreto de pruebas)
secret = "whsec_test123"
payload = {
    "type": "codi.qr.payment_received",
    "numRef": f"MIL-{milestone.id}",
    "transactionId": "test_123",
    "amount": float(milestone.amount)
}
payload_bytes = json.dumps(payload).encode('utf-8')

wh = Webhook(secret)
msg_id = "msg_123"
timestamp = datetime.datetime.now(datetime.timezone.utc)
signature = wh.sign(msg_id, timestamp, payload_bytes)

headers = {
    "Content-Type": "application/json",
    "webhook-id": msg_id,
    "webhook-timestamp": str(int(timestamp.timestamp())),
    "webhook-signature": signature
}

# 3. Enviar el webhook
url = "http://127.0.0.1:8000/api/webhook/pey/"
response = requests.post(url, data=payload_bytes, headers=headers)
print(f"✅ Respuesta del servidor: {response.status_code} - {response.text}")
