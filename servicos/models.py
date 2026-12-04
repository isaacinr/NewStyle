from django.db import models
from usuarios.models import Usuario


class Especialidade(models.Model):
    id_especialidade = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nome


class Barbeiro(models.Model):
    id_barbeiro = models.AutoField(primary_key=True)
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='barbeiro')
    bio = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='barbeiros/', blank=True, null=True)
    ativo = models.BooleanField(default=True)
    especialidades = models.ManyToManyField(
        Especialidade,
        through='BarbeiroEspecialidade',
        related_name='barbeiros'
    )

    def __str__(self):
        return f"Barbeiro: {self.usuario.nome}"


class BarbeiroEspecialidade(models.Model):
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.CASCADE)
    especialidade = models.ForeignKey(Especialidade, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('barbeiro', 'especialidade')


class DisponibilidadeBarbeiro(models.Model):
    DIAS_SEMANA = [
        (0, 'Segunda-feira'),
        (1, 'Terça-feira'),
        (2, 'Quarta-feira'),
        (3, 'Quinta-feira'),
        (4, 'Sexta-feira'),
        (5, 'Sábado'),
        (6, 'Domingo'),
    ]

    id_disponibilidade = models.AutoField(primary_key=True)
    barbeiro = models.ForeignKey(Barbeiro, on_delete=models.CASCADE, related_name='disponibilidades')
    dia_semana = models.IntegerField(choices=DIAS_SEMANA)
    hora_inicio = models.TimeField()
    hora_fim = models.TimeField()

    def __str__(self):
        return f"{self.barbeiro.usuario.nome} - {self.get_dia_semana_display()} ({self.hora_inicio} às {self.hora_fim})"


class Servico(models.Model):
    id_servico = models.AutoField(primary_key=True)
    nome = models.CharField(max_length=100)
    descricao = models.TextField()
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    duracao_min = models.IntegerField(help_text="Duração em minutos")
    xp_gerado = models.IntegerField(default=10)
    prompt_ia = models.TextField(blank=True, null=True)
    imagem_exemplo = models.ImageField(upload_to='servicos/', blank=True, null=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nome} - R$ {self.preco} (+{self.xp_gerado} XP)"
