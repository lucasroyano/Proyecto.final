import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'djecommerce.settings.development')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()
username = 'admin'
password = 'admin123'
email = 'admin@example.com'

try:
    if User.objects.filter(username=username).exists():
        u = User.objects.get(username=username)
        u.set_password(password)
        u.is_staff = True
        u.is_superuser = True
        u.save()
        print(f"Update: Password for user '{username}' has been reset to '{password}'.")
    else:
        User.objects.create_superuser(username, email, password)
        print(f"Create: Superuser '{username}' created with password '{password}'.")
except Exception as e:
    print(f"Error: {e}")
