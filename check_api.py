import os, json, urllib.request
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from workspace.models import Milestone

m = Milestone.objects.filter(status='PENDING').first()
if not m:
    print('NO_PENDING')
    raise SystemExit

print('HITO_ID:', m.id)
print('STATUS:', m.status)
print('AMOUNT:', m.amount)

url = f'http://127.0.0.1:8000/api/milestone/{m.id}/status/'
try:
    with urllib.request.urlopen(url) as resp:
        data = json.loads(resp.read().decode())
        print('API_RESPONSE:', json.dumps(data))
except Exception as e:
    print('API_ERROR:', e)
