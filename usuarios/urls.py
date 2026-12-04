from django.urls import path

from . import views

urlpatterns = [
    path('visagismo/', views.visagismo_ia, name='visagismo_ia'),
    path('login/', views.login_view, name='login'),
    path('cadastro/', views.cadastro_view, name='cadastro'),
    path('perfil/', views.perfil_view, name='perfil'),
    path('painel/', views.painel_admin_view, name='painel_admin'),
    path('sair/', views.logout_view, name='logout'),
]
