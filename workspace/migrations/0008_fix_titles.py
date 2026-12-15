from django.db import migrations
import re

def fix_titles(apps, schema_editor):
    Milestone = apps.get_model('workspace', 'Milestone')
    for m in Milestone.objects.all():
        t = m.title or ''
        t = re.sub(r'Ejecuci\S*n', 'Ejecuci\u00f3n', t)
        t = re.sub(r'Diagn\S*stico', 'Diagn\u00f3stico', t)
        if t != (m.title or ''):
            m.title = t
            m.save(update_fields=['title'])

class Migration(migrations.Migration):
    dependencies = [
        ('workspace', '0007_milestone_is_advance'),
    ]
    operations = [
        migrations.RunPython(fix_titles, migrations.RunPython.noop),
    ]
