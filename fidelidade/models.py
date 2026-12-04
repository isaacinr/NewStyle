from django.db import models
from usuarios.models import Cliente
from agendamentos.models import Agendamento

class Recompensa(models.Model):
    id_recompensa = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    descricao = models.TextField()
    custo_xp = models.IntegerField()
    imagem = models.ImageField(upload_to='recompensas/', blank=True, null=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nome} ({self.custo_xp} XP)"


class Resgate(models.Model):
    STATUS_RESGATE = [
        ('pendente', 'Pendente'),
        ('resgatado', 'Resgatado'),
        ('cancelado', 'Cancelado'),
    ]

    id_resgate = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='resgates')
    recompensa = models.ForeignKey(Recompensa, on_delete=models.CASCADE)
    data_resgate = models.DateTimeField(auto_now_add=True)
    xp_gasto = models.IntegerField()
    status = models.CharField(max_length=20, choices=STATUS_RESGATE, default='pendente')
    codigo_voucher = models.CharField(max_length=32, unique=True, blank=True, null=True)
    utilizado = models.BooleanField(default=False)
    resgatado_em = models.DateTimeField(blank=True, null=True)


class MovimentacaoXP(models.Model):
    TIPO_MOV = [
        ('ganho', 'Ganho por Serviço'),
        ('resgate', 'Resgate de Recompensa'),
    ]

    id_movimentacao = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='movimentacoes_xp')
    agendamento = models.ForeignKey(Agendamento, on_delete=models.SET_NULL, blank=True, null=True)
    resgate = models.ForeignKey(Resgate, on_delete=models.SET_NULL, blank=True, null=True)
    tipo = models.CharField(max_length=20, choices=TIPO_MOV)
    pontos = models.IntegerField()
    criado_em = models.DateTimeField(auto_now_add=True)