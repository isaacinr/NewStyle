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

    CURVATURA_CHOICES = [
        ('1', 'Tipo 1 — Liso'),
        ('2A', '2A — Ondulado Suave'),
        ('2B', '2B — Ondulado Definido'),
        ('2C', '2C — Ondulado Intenso'),
        ('3A', '3A — Cacheado Aberto'),
        ('3B', '3B — Cacheado Definido'),
        ('3C', '3C — Cacheado Fechado'),
        ('4A', '4A — Crespo Definido'),
        ('4B', '4B — Crespo Zigue-Zague'),
        ('4C', '4C — Crespo Denso'),
    ]

    id_cliente = models.AutoField(primary_key=True)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='cliente')
    data_nascimento = models.DateField(blank=True, null=True)
    saldo_xp = models.IntegerField(default=0)
    nivel = models.CharField(max_length=20, choices=NIVEL_CHOICES, default='bronze')
    formato_rosto = models.CharField(max_length=20, choices=FORMATO_ROSTO_CHOICES, blank=True, null=True)
    curvatura_cabelo = models.CharField(max_length=5, choices=CURVATURA_CHOICES, blank=True, null=True)
    foto = models.ImageField(upload_to='clientes/', blank=True, null=True)

    def __str__(self):
        return f"Cliente: {self.usuario.nome} - {self.saldo_xp} XP"


class ReferenciaCorte(models.Model):
    """Catálogo de referências visuais de cortes por formato de rosto e curvatura."""

    titulo = models.CharField(max_length=120)
    formato_rosto = models.CharField(
        max_length=20,
        choices=Cliente.FORMATO_ROSTO_CHOICES,
    )
    curvatura_cabelo = models.CharField(
        max_length=5,
        choices=Cliente.CURVATURA_CHOICES,
    )
    imagem = models.ImageField(
        upload_to='referencias_cortes/',
        blank=True,
        null=True,
    )
    descricao = models.TextField(blank=True)
    servico = models.ForeignKey(
        'servicos.Servico',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referencias_visagismo',
    )
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Referência de Corte'
        verbose_name_plural = 'Referências de Cortes'
        ordering = ['titulo']

    def __str__(self):
        return f"{self.titulo} ({self.get_formato_rosto_display()} • {self.curvatura_cabelo})"
