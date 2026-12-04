from django.db import models
from usuarios.models import Cliente
from servicos.models import Barbeiro, Servico

class Agendamento(models.Model):
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('confirmado', 'Confirmado'),
        ('concluido', 'Concluído'),
        ('cancelado', 'Cancelado'),
    ]

    id_agendamento = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='agendamentos')
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.CASCADE, related_name='agendamentos')
    data_hora_inicio = models.DateTimeField()
    data_hora_fim = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    valor_total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    xp_gerado = models.IntegerField(default=0)
    observacao = models.TextField(blank=True, null=True)
    xp_creditado = models.BooleanField(default=False)
    servicos = models.ManyToManyField(Servico, through='ItemAgendamento')

    def __str__(self):
        return f"Agendamento #{self.id_agendamento} - {self.cliente.usuario.nome}"


class ItemAgendamento(models.Model):
    id_item = models.AutoField(primary_key=True)
    agendamento = models.ForeignKey(Agendamento, on_delete=models.CASCADE)
    servico = models.ForeignKey(Servico, on_delete=models.CASCADE)
    preco_cobrado = models.DecimalField(max_digits=10, decimal_places=2)
    duracao_min = models.IntegerField()
