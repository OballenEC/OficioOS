import os, json, datetime, uuid, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

import requests
from workspace.models import Milestone
from standardwebhooks.webhooks import Webhook

milestone = Milestone.objects.filter(status='PENDING').first()
if not milestone:
    print("No hay hitos pendientes")
    raise SystemExit

print(f"Hito: ID={milestone.id} | {milestone.title} | ${milestone.amount}")

secret = "whsec_test123"
payload = {
    "type": "codi.qr.payment_received",
    "numRef": f"MIL-{milestone.id}",
    "transactionId": str(uuid.uuid4()),
    "amount": float(milestone.amount),
}
payload_bytes = json.dumps(payload).encode('utf-8')

wh = Webhook(secret)
msg_id = f"msg_{uuid.uuid4()}"
timestamp = datetime.datetime.now(datetime.timezone.utc)
signature = wh.sign(msg_id, timestamp, payload_bytes)

headers = {
    "Content-Type": "application/json",
    "webhook-id": msg_id,
    "webhook-timestamp": str(int(timestamp.timestamp())),
    "webhook-signature": signature,
}

url = "http://127.0.0.1:8000/api/webhook/pey/"
response = requests.post(url, data=payload_bytes, headers=headers)
print(f"Respuesta: {response.status_code} - {response.text}")
