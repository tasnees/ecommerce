import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.contrib.auth.models import User

username = 'admin'
email = 'admin@example.com'
password = 'admin123456'

if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(username, email, password)
    print(f"Superuser '{username}' created successfully.")
else:
    print(f"User '{username}' already exists.")

# Also ensure there's an email-based login user as per previous views
user_email = 'admin@ceramic.co'
if not User.objects.filter(email=user_email).exists():
    # Creating another account that matches the placeholder email in the login form
    User.objects.create_superuser('admin_ceramic', user_email, 'admin123')
    print(f"Superuser 'admin_ceramic' created with email '{user_email}'.")
else:
    print(f"User with email '{user_email}' already exists.")

with open('admin_created.txt', 'w') as f:
    f.write('done')
