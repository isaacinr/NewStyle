from django.urls import path

from . import views

urlpatterns = [
    path('servicos/', views.lista_servicos, name='lista_servicos'),
    path('barbeiros/', views.lista_barbeiros, name='lista_barbeiros'),
]
