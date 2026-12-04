from django.contrib import admin
from django.urls import include, path

from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('', include('servicos.urls')),
    path('', include('agendamentos.urls')),
    path('', include('fidelidade.urls')),
    path('', include('usuarios.urls')),
]
