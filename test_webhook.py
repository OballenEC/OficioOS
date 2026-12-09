import requests
import json
import datetime
from standardwebhooks.webhooks import Webhook

# El mismo secreto que pusiste en el .env
secret = "whsec_test123"
url = "http://127.0.0.1:8000/api/webhook/pey/"

# Los datos que supuestamente envía Pey
payload = {
    "type": "codi.qr.payment_received",
    "numRef": "ORD-1",
    "transactionId": "test123",
    "amount": 70.0
}

payload_str = json.dumps(payload)
payload_bytes = payload_str.encode('utf-8')

# Generamos la firma criptográfica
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

# Enviamos la petición a nuestro Django
response = requests.post(url, data=payload_bytes, headers=headers)
print("Respuesta del servidor:", response.status_code, response.text)
