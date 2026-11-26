from django.urls import path
from analyzer.views import home
urlpatterns=[path('',home,name='home')]
