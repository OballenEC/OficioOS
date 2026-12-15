import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from workspace.models import Project
from marketplace.models import Proposal

admin = User.objects.filter(is_superuser=True).first()
cliente = User.objects.filter(username__startswith='cliente_').first()
pro = User.objects.filter(username__startswith='pro_').first()

c = Client()
c.force_login(admin)

public = ['/', '/users/login/', '/users/register/client/', '/users/register/professional/', '/how-it-works/']
admin_urls = ['/dashboard/', '/client-dashboard/', '/market/board/', '/users/profile/', '/users/talent/', '/inbox/', '/admin/']

print('=== PUBLICAS ===')
for url in public:
    r = c.get(url, follow=True)
    print(url, '->', r.status_code)

print('=== ADMIN ===')
for url in admin_urls:
    r = c.get(url, follow=True)
    print(url, '->', r.status_code)

p = Project.objects.first()
if p:
    for url in [f'/project/{p.id}/', f'/project/{p.id}/ai-guide/']:
        r = c.get(url, follow=True)
        print(url, '->', r.status_code)
    m = p.milestones.first()
    if m:
        r = c.get(f'/pay/milestone/{m.id}/', follow=True)
        print(f'/pay/milestone/{m.id}/', '->', r.status_code)

prop = Proposal.objects.first()
if prop and hasattr(prop, 'share_link'):
    r = c.get(f'/market/p/{prop.share_link.token}/', follow=True)
    print('/market/p/<token>/', '->', r.status_code)

print('=== ROLES ===')
if cliente:
    c2 = Client(); c2.force_login(cliente)
    r = c2.get('/dashboard/', follow=False)
    print('cliente->/dashboard/', r.status_code, r.get('Location', ''))
    r = c2.get('/client-dashboard/', follow=False)
    print('cliente->/client-dashboard/', r.status_code)
if pro:
    c3 = Client(); c3.force_login(pro)
    r = c3.get('/client-dashboard/', follow=False)
    print('pro->/client-dashboard/', r.status_code, r.get('Location', ''))
    r = c3.get('/dashboard/', follow=False)
    print('pro->/dashboard/', r.status_code)
