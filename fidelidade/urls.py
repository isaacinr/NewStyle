from django.urls import path

from . import views

urlpatterns = [
    path('fidelidade/', views.clube_fidelidade, name='clube_fidelidade'),
    path(
        'fidelidade/recompensas/',
        views.lista_recompensas_admin,
        name='lista_recompensas_admin',
    ),
    path(
        'fidelidade/recompensas/nova/',
        views.criar_recompensa,
        name='criar_recompensa',
    ),
    path(
        'fidelidade/recompensas/<int:pk>/',
        views.detalhe_recompensa,
        name='detalhe_recompensa',
    ),
    path(
        'fidelidade/recompensas/<int:pk>/editar/',
        views.editar_recompensa,
        name='editar_recompensa',
    ),
    path(
        'fidelidade/recompensas/<int:pk>/excluir/',
        views.excluir_recompensa,
        name='excluir_recompensa',
    ),
    path('fidelidade/resgatar/<int:id_recompensa>/', views.resgatar_recompensa, name='resgatar_recompensa'),
]
