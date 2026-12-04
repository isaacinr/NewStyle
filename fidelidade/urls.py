from django.urls import path

from . import views

urlpatterns = [
    path('fidelidade/', views.clube_fidelidade, name='clube_fidelidade'),
    path('fidelidade/resgatar/<int:id_recompensa>/', views.resgatar_recompensa, name='resgatar_recompensa'),
]
