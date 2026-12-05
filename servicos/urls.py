from django.urls import path

from . import views

urlpatterns = [
    path('painel/', views.painel_admin, name='painel_admin'),
    path('servicos/', views.lista_servicos, name='lista_servicos'),
    path('servicos/novo/', views.criar_servico, name='criar_servico'),
    path('servicos/<int:pk>/', views.detalhe_servico, name='detalhe_servico'),
    path('servicos/<int:pk>/editar/', views.editar_servico, name='editar_servico'),
    path('servicos/<int:pk>/excluir/', views.excluir_servico, name='excluir_servico'),
    path('barbeiros/', views.lista_barbeiros, name='lista_barbeiros'),
    path('barbeiros/novo/', views.criar_barbeiro, name='criar_barbeiro'),
    path('barbeiros/<int:pk>/', views.detalhe_barbeiro, name='detalhe_barbeiro'),
    path('barbeiros/<int:pk>/editar/', views.editar_barbeiro, name='editar_barbeiro'),
    path('barbeiros/<int:pk>/excluir/', views.excluir_barbeiro, name='excluir_barbeiro'),
]
