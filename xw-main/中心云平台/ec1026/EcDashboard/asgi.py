"""
ASGI config for EcDashboard project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/3.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.envcreate_useriron.setdefault('DJANGO_SETTINGS_MODULE', 'EcDashboard.settings')

application = get_asgi_application()

def create_user():
    username = "imooc"
    password = "123"
    print("创建用户...")
    User = get_user_model()
    User.objects.create_user(
        username=username,
        password=password
    ).save()

from django.contrib.auth import get_user_model


create_user()