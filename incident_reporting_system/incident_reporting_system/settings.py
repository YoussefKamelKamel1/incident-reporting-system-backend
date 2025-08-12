from pathlib import Path
import os
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'token'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True
#EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'youssefkamelkamel9@gmail.com'  # Replace with your Gmail
EMAIL_HOST_PASSWORD = 'dfph uggz tkpg cmwd'  # Use an App Password, NOT your real password

ALLOWED_HOSTS = []

from datetime import timedelta

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),  # Access token valid for 60 minutes
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),     # Refresh token valid for 7 days
    "ROTATE_REFRESH_TOKENS": True,  # Generate a new refresh token upon use
    "BLACKLIST_AFTER_ROTATION": True,  # Blacklist old refresh tokens after rotation
    "ALGORITHM": "HS256",  # Hashing algorithm for JWT
    "SIGNING_KEY": SECRET_KEY,  # Use Django secret key for signing
    "AUTH_HEADER_TYPES": ("Bearer",),
    'USER_ID_FIELD': 'email',
    'USER_ID_CLAIM': 'user_id',
}

# Application definition

INSTALLED_APPS = [
     'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party apps
      
    'rest_framework',
    'rest_framework.authtoken',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    # Custom apps
    'users',
    'report_incident',
    'corsheaders',
    'task_assignment',
    'ai',
    'analytics',
    'report_similarity',
    'notifications'
]

AUTH_USER_MODEL = 'users.CustomUser'

# In settings.py
#LOGIN_URL = '/api/users/login/'  # Set this to match the actual login URL

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',  # Change to JWTAuthentication
         'rest_framework.authentication.SessionAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',  # Keep the permission as is
    ),
}

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
     'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'incident_reporting_system.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
         'DIRS': [BASE_DIR / "templates"], 
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'incident_reporting_system.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': '/data/db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'


# Media files configuration for profile pictures and other uploads.
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

JAZZMIN_SETTINGS = {
    "site_title": "AIU Admin Portal",
    "site_header": "Incident Reporting Admin",
    "site_brand": "Dashboard",
    "welcome_sign": "Welcome to the AIU Incident Reporting System",
    "copyright": "© 2025 Alamein International University",

    # Sidebar and navigation
    "show_sidebar": True,
    "navigation_expanded": True,

    # App/model visibility
    "hide_apps": [],
    "hide_models": [],

    # App ordering (optional)
    "order_with_respect_to": ["incident_reporting_system"],

    # Icons
    "icons": {
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "incident_reporting_system.CustomUser": "fas fa-user-shield",
        
    },

    # Theme
    "theme": "darkly",

    # LOGO — point to the static URL (ensure the file is in static/incident_reporting_system/images/)
    "site_logo": "/images/logo.png",
    "site_logo_classes": "rounded border border-primary",  # You can adjust these classes as needed.

    # Now, load your custom CSS file:
    "custom_css": "css/admin_custom.css",
    "custom_js": None,
}







# Jazzmin Admin interface settings
# JAZZMIN_SETTINGS = {
#     "site_title": "AIU Admin Portal",
#     "site_header": "Incident Reporting Admin",
#     "site_brand": "AIU Dashboard",
#     "welcome_sign": "Welcome to the AIU Incident Reporting System",
#     "copyright": "© 2025 Alamein International University",

#     # Sidebar and navigation
#     "show_sidebar": True,
#     "navigation_expanded": True,

#     # App/model visibility
#     "hide_apps": [],
#     "hide_models": [],

#     # App ordering
#     "order_with_respect_to": ["incident_reporting_system", "incident_tracking"],

#     # Icons
#     "icons": {
#         "auth.user": "fas fa-user",
#         "auth.Group": "fas fa-users",
#         "incident_reporting_system.CustomUser": "fas fa-user-shield",
#         "incident_tracking.Incident": "fas fa-exclamation-triangle",
#     },

#     # Theme
#     "theme": "darkly",

#     "site_logo": "/static/incident_reporting_system/images/Alamein_University_Final_Logo.png",
#     "site_logo_classes": "img-circle elevation-3",

#     "custom_css": None,
#     "custom_js": None,
# }
ALLOWED_HOSTS = [
    'localhost',
    '127.0.0.1',
    'testserver',
    'horus.discovery.cs.vt.edu',  # No need for http:// or www
]
CSRF_TRUSTED_ORIGINS = [
    'https://horus.discovery.cs.vt.edu', 
    'https://www.horus.discovery.cs.vt.edu',
]

CORS_ALLOW_ALL_ORIGINS = True

CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    'https://horus.discovery.cs.vt.edu',
    'https://www.horus.discovery.cs.vt.edu',
]


CORS_ALLOW_CREDENTIALS = True


# Hugging Face API token and headers.
HF_API_TOKEN = "token"  # Replace with your HF token
HF_HEADERS = {"Authorization": f"Bearer {HF_API_TOKEN}"}

# OpenRouter API token and initialization.
OPENROUTER_API_KEY = "token"  # Replace with your OpenRouter API key
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
from openai import OpenAI
OPENROUTER_CLIENT = OpenAI(
    base_url=OPENROUTER_BASE_URL,
    api_key=OPENROUTER_API_KEY,
)