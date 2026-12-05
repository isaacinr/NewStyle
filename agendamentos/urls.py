from django.urls import path

from . import views

urlpatterns = [
    path('agendar/', views.criar_agendamento, name='criar_agendamento'),
    path('meus-agendamentos/', views.meus_agendamentos, name='meus_agendamentos'),
    path(
        'agendamentos/<int:pk>/',
        views.detalhe_agendamento,
        name='detalhe_agendamento',
    ),
    path(
        'agendamentos/<int:pk>/editar/',
        views.editar_agendamento,
        name='editar_agendamento',
    ),
    path(
        'agendamentos/<int:pk>/cancelar/',
        views.cancelar_agendamento,
        name='cancelar_agendamento',
    ),
    path(
        'agendamentos/<int:pk>/excluir/',
        views.excluir_agendamento,
        name='excluir_agendamento',
    ),
    path(
        'agendamentos/<int:pk>/concluir/',
        views.concluir_agendamento,
        name='concluir_agendamento',
    ),
]
