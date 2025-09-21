# Django Project Setup - Reflexo

Guía completa de instalación y configuración para el proyecto Django Reflexo.

## 📋 Requisitos del Sistema

- Python 3.8+ 
- MySQL 8.0+
- pip (gestor de paquetes de Python)
- Virtualenv (recomendado)

## 🚀 Instalación Paso a Paso

### 1. Preparar Entorno Virtual

```bash
# Crear entorno virtual
python -m venv reflexo_env

# Activar entorno virtual
# Windows
reflexo_env\Scripts\activate
# Linux/Mac
source reflexo_env/bin/activate

# Verificar activación
which python  # Debe mostrar ruta del entorno virtual
```

### 2. Instalar Dependencias

```bash
# Core Django
pip install django
pip install djangorestframework
pip install djangorestframework-simplejwt

# Base de datos
pip install mysqlclient

# Configuración y variables
pip install python-decouple

# APIs y filtros
pip install django-filter
pip install django-cors-headers

# Procesamiento asíncrono
pip install celery
pip install django-celery-beat
pip install django-celery-results

# Archivos y media
pip install Pillow
pip install XlsxWriter
pip install whitenoise

# Verificar instalación
pip list
```

### 3. Configurar Base de Datos MySQL

```sql
-- Conectar a MySQL como root
mysql -u root -p

-- Crear base de datos
CREATE DATABASE reflexo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Crear usuario (opcional pero recomendado)
CREATE USER 'reflexo_user'@'localhost' IDENTIFIED BY 'tu_password_seguro';
GRANT ALL PRIVILEGES ON reflexo.* TO 'reflexo_user'@'localhost';
FLUSH PRIVILEGES;

-- Verificar creación
SHOW DATABASES;
SELECT User FROM mysql.user WHERE User = 'reflexo_user';

-- Salir
EXIT;
```

### 4. Crear Estructura de Carpetas

```bash
# Crear carpeta de logs
mkdir logs
touch logs/.gitkeep

# Estructura recomendada del proyecto
project_root/
├── logs/
│   ├── .gitkeep
│   ├── django.log
│   └── celery.log
├── media/
├── static/
├── staticfiles/
├── templates/
└── apps/
```

### 5. Configurar Variables de Entorno

Crear archivo `.env` en la raíz del proyecto:

```bash
# Crear archivo .env
touch .env
```

Contenido del archivo `.env`:
```env
# Django Settings
SECRET_KEY=tu_secret_key_super_seguro_aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de Datos
DB_NAME=reflexo
DB_USER=reflexo_user
DB_PASSWORD=tu_password_seguro
DB_HOST=localhost
DB_PORT=3306

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email (opcional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=tu_email@gmail.com
EMAIL_HOST_PASSWORD=tu_app_password

# Media y Static
MEDIA_ROOT=/path/to/media
STATIC_ROOT=/path/to/static
```

### 6. Configurar settings.py

```python
# settings.py - Configuración principal
import os
from decouple import config
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Seguridad
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')

# Aplicaciones instaladas
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party apps
    'rest_framework',
    'rest_framework_simplejwt',
    'django_filters',
    'corsheaders',
    'django_celery_beat',
    'django_celery_results',
    
    # Local apps
    # 'apps.core',
    # 'apps.users',
    # 'apps.api',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Base de datos
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT'),
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# Archivos estáticos y media
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'django.log'),
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}
```

## 🔄 Migraciones de Base de Datos

### Comandos Esenciales

```bash
# 1. Crear migraciones iniciales
python manage.py makemigrations

# 2. Verificar migraciones antes de aplicar
python manage.py showmigrations

# Output esperado:
# admin
#  [ ] 0001_initial
#  [ ] 0002_logentry_remove_auto_add
# auth
#  [ ] 0001_initial
#  [ ] 0002_alter_permission_name_max_length
# contenttypes
#  [ ] 0001_initial

# 3. Aplicar migraciones
python manage.py migrate

# 4. Verificar migraciones aplicadas
python manage.py showmigrations

# Output después de migrate:
# admin
#  [X] 0001_initial
#  [X] 0002_logentry_remove_auto_add
# auth
#  [X] 0001_initial
#  [X] 0002_alter_permission_name_max_length

# 5. Crear superusuario
python manage.py createsuperuser
```

### Comandos Avanzados de Migraciones

```bash
# Ver SQL de una migración específica
python manage.py sqlmigrate app_name 0001

# Migración fake (marcar como aplicada sin ejecutar)
python manage.py migrate app_name 0001 --fake

# Deshacer migraciones
python manage.py migrate app_name 0001

# Verificar estado de la base de datos
python manage.py dbshell
```

## ✅ Verificación de Instalación

### 1. Verificar Dependencias

```bash
# Generar requirements.txt
pip freeze > requirements.txt

# Verificar paquetes críticos
pip show django
pip show mysqlclient
pip show celery
```

### 2. Verificar Conexión a Base de Datos

```bash
# Test de conexión
python manage.py dbshell

# En el shell MySQL:
SHOW TABLES;
SELECT DATABASE();
EXIT;
```

### 3. Verificar Configuración Django

```bash
# Verificar configuración
python manage.py check

# Verificar configuración específica
python manage.py check --deploy

# Verificar modelos
python manage.py validate
```

### 4. Verificar Migraciones

```bash
# Estado actual de migraciones
python manage.py showmigrations

# Migraciones pendientes
python manage.py showmigrations --plan
```

## 🏃‍♂️ Ejecutar el Proyecto

```bash
# Servidor de desarrollo
python manage.py runserver

# Servidor en IP específica
python manage.py runserver 0.0.0.0:8000

# Verificar en navegador
http://localhost:8000/admin/
```

## 🔧 Configuración de Celery (Opcional)

### 1. Instalar Redis

```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS con Homebrew
brew install redis

# Windows - Descargar de https://redis.io/download
```

### 2. Configurar Celery

```python
# celery.py
import os
from celery import Celery
from decouple import config

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')

app = Celery('reflexo')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Configuración
CELERY_BROKER_URL = config('CELERY_BROKER_URL', default='redis://localhost:6379/0')
CELERY_RESULT_BACKEND = config('CELERY_RESULT_BACKEND', default='redis://localhost:6379/0')
```

### 3. Ejecutar Celery

```bash
# Worker
celery -A project worker --loglevel=info

# Beat scheduler
celery -A project beat --loglevel=info

# Flower (monitoreo)
pip install flower
celery -A project flower
```

## 📋 Checklist de Verificación

- [ ] Entorno virtual creado y activado
- [ ] Todas las dependencias instaladas
- [ ] Base de datos MySQL creada
- [ ] Usuario de base de datos configurado
- [ ] Archivo `.env` creado con variables
- [ ] Carpeta `logs/` creada
- [ ] Migraciones iniciales aplicadas
- [ ] Superusuario creado
- [ ] Servidor de desarrollo funciona
- [ ] Admin panel accesible
- [ ] Tests básicos pasan

## 🚨 Troubleshooting

### Error: mysqlclient installation failed

```bash
# Ubuntu/Debian
sudo apt-get install python3-dev default-libmysqlclient-dev build-essential

# CentOS/RHEL
sudo yum install python3-devel mysql-devel gcc

# macOS
brew install mysql
export PATH="/usr/local/opt/mysql/bin:$PATH"
```

### Error: Access denied for user

```sql
-- Verificar usuario y permisos
SELECT User, Host FROM mysql.user WHERE User = 'reflexo_user';
SHOW GRANTS FOR 'reflexo_user'@'localhost';

-- Re-crear usuario si es necesario
DROP USER 'reflexo_user'@'localhost';
CREATE USER 'reflexo_user'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON reflexo.* TO 'reflexo_user'@'localhost';
```

### Error: No migrations to apply

```bash
# Forzar creación de migraciones
python manage.py makemigrations --empty app_name

# Verificar apps instaladas
python manage.py diffsettings | grep INSTALLED_APPS
```

## 📁 Estructura Final del Proyecto

```
reflexo/
├── .env
├── .gitignore
├── manage.py
├── requirements.txt
├── README.md
├── logs/
│   ├── .gitkeep
│   ├── django.log
│   └── celery.log
├── media/
├── static/
├── staticfiles/
├── templates/
├── apps/
│   ├── __init__.py
│   ├── core/
│   ├── users/
│   └── api/
└── project/
    ├── __init__.py
    ├── settings.py
    ├── urls.py
    ├── wsgi.py
    ├── celery.py
    └── asgi.py
```

## 🔗 Recursos Adicionales

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [MySQL Documentation](https://dev.mysql.com/doc/)

---

**⚠️ Notas Importantes:**
- Mantén `.env` fuera del control de versiones
- Usa contraseñas seguras para la base de datos
- Configura logs rotativos en producción
- Considera usar Docker para desarrollo