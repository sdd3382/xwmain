import os

try:
    from django.conf import settings
    _db = settings.DATABASES['default']
    db_config = {
        'host': _db['HOST'],
        'port': _db['PORT'],
        'user': _db['USER'],
        'password': _db['PASSWORD'],
        'database': _db['NAME'],
        'charset': 'utf8'
    }
except Exception:
    db_config = {
        'host': "10.112.130.111",
        'port': 3306,
        'user': "root",
        'password': "123456",
        'database': "ec-dashboard-db",
        'charset': 'utf8'
    }