from django.urls import path

from . import views

urlpatterns = [
    path('visagismo/', views.visagismo_ia, name='visagismo_ia'),
    path('visagismo/simular-ia/', views.simular_provador_ia, name='simular_provador_ia'),
    path('login/', views.login_view, name='login'),
    path('cadastro/', views.cadastro_view, name='cadastro'),
    path('perfil/', views.perfil_view, name='perfil'),
    path('perfil/editar/', views.editar_perfil_view, name='editar_perfil'),
    path('sair/', views.logout_view, name='logout'),
    path('gerenciar/', views.lista_usuarios_view, name='lista_usuarios'),
    path('gerenciar/novo/', views.criar_usuario_view, name='criar_usuario'),
    path('gerenciar/<int:pk>/', views.detalhe_usuario_view, name='detalhe_usuario'),
    path('gerenciar/<int:pk>/editar/', views.editar_usuario_view, name='editar_usuario'),
    path('gerenciar/<int:pk>/excluir/', views.excluir_usuario_view, name='excluir_usuario'),
]
