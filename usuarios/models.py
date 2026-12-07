from django.db import models
from django.contrib.auth.models import AbstractUser


class Usuario(AbstractUser):
    PERFIL_CHOICES = [
        ('cliente', 'Cliente'),
        ('barbeiro', 'Barbeiro'),
        ('admin', 'Administrador'),
    ]

    # O AbstractUser já traz username, email, password, is_active (ativo) e date_joined (criado_em)
    nome = models.CharField(max_length=150)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    perfil = models.CharField(max_length=20, choices=PERFIL_CHOICES, default='cliente')

    def __str__(self):
        return f"{self.nome} ({self.get_perfil_display()})"


class Cliente(models.Model):
    NIVEL_CHOICES = [
        ('bronze', 'Bronze'),
        ('prata', 'Prata'),
        ('ouro', 'Ouro'),
        ('diamante', 'Diamante'),
    ]

    FORMATO_ROSTO_CHOICES = [
        ('oval', 'Oval'),
        ('quadrado', 'Quadrado'),
        ('redondo', 'Redondo'),
        ('triangular', 'Triangular'),
        ('diamante', 'Diamante'),
    ]

    id_cliente = models.AutoField(primary_key=True)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='cliente')
    data_nascimento = models.DateField(blank=True, null=True)
    saldo_xp = models.IntegerField(default=0)
    nivel = models.CharField(max_length=20, choices=NIVEL_CHOICES, default='bronze')
    formato_rosto = models.CharField(max_length=20, choices=FORMATO_ROSTO_CHOICES, blank=True, null=True)
    foto = models.ImageField(upload_to='clientes/', blank=True, null=True)

    def __str__(self):
        return f"Cliente: {self.usuario.nome} - {self.saldo_xp} XP"
