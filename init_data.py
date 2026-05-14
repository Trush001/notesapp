from userapp.models import Category, User
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'batchproject.settings')
django.setup()

def init_data():
    Category.objects.get_or_create(name='Personal')
    Category.objects.get_or_create(name='Work')
    Category.objects.get_or_create(name='Study')
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Superuser 'admin' created with password 'admin123'")
    else:
        print("Superuser 'admin' already exists")

if __name__ == '__main__':
    init_data()
