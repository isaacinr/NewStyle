from django.contrib import admin
from django.urls import include, path

from . import views

# Personalização dos títulos do Django Admin em português
admin.site.site_header = 'NewStyle — Painel Administrativo'
admin.site.site_title = 'NewStyle — Administração'
admin.site.index_title = 'Gestão da Barbearia'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('', include('servicos.urls')),
    path('', include('agendamentos.urls')),
    path('', include('fidelidade.urls')),
    path('', include('usuarios.urls')),
]
