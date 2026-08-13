from django.db import migrations
from django.contrib.auth.hashers import make_password

# username: vekalatakhaneh1@Admin
# password: U]o0#X74hcu4
def create_primary_admin(apps, schema_editor):
    CustomUser = apps.get_model('accounts', 'CustomUser')

    if not CustomUser.objects.filter(username='vekalatakhaneh1@Admin').exists():
        CustomUser.objects.create(
            username='vekalatakhaneh1@Admin',
            password=make_password('U]o0#X74hcu4'),
            role='admin',
            first_name='مدیر',
            last_name='سیستم',
            is_staff=False,
            is_superuser=False
        )


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_primary_admin),
    ]
