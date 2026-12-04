from django.urls import path

from . import views

urlpatterns = [
    path('fidelidade/', views.clube_fidelidade, name='clube_fidelidade'),
]
