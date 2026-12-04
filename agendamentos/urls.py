from django.urls import path

from . import views

urlpatterns = [
    path('agendar/', views.criar_agendamento, name='criar_agendamento'),
    path('meus-agendamentos/', views.meus_agendamentos, name='meus_agendamentos'),
]
