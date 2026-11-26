import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
SECRET_KEY=os.environ.get('SECRET_KEY','local-development-only-not-for-production')
DEBUG=os.environ.get('DEBUG','1')=='1'
ALLOWED_HOSTS=['localhost','127.0.0.1']+([os.environ['RENDER_EXTERNAL_HOSTNAME']] if os.environ.get('RENDER_EXTERNAL_HOSTNAME') else [])
ROOT_URLCONF='fasta_analyzer.urls'
INSTALLED_APPS=['django.contrib.staticfiles','analyzer']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','django.middleware.csrf.CsrfViewMiddleware']
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request']}}]
STATIC_URL='/static/'
STATIC_ROOT=BASE_DIR/'staticfiles'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
DATA_UPLOAD_MAX_MEMORY_SIZE=12000000
SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
