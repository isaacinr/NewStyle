from django.shortcuts import render

from servicos.models import Barbeiro, Servico

from .models import Agendamento


def criar_agendamento(request):
    """Renderiza a tela base para criação de um novo agendamento."""
    servicos = Servico.objects.filter(ativo=True).order_by('nome')
    barbeiros = Barbeiro.objects.filter(ativo=True).select_related('usuario').order_by('id_barbeiro')
    context = {
        'servicos': servicos,
        'barbeiros': barbeiros,
    }
    return render(request, 'agendamentos/criar_agendamento.html', context)


def meus_agendamentos(request):
    """Renderiza a agenda e histórico de agendamentos do cliente."""
    if request.user.is_authenticated:
        cliente = getattr(request.user, 'cliente', None)
        if cliente is not None:
            agendamentos = Agendamento.objects.filter(cliente=cliente)
        elif request.user.is_staff:
            agendamentos = Agendamento.objects.all()
        else:
            agendamentos = Agendamento.objects.none()
        agendamentos = (
            agendamentos.select_related('cliente__usuario', 'barbeiro__usuario')
            .prefetch_related('servicos')
            .order_by('-data_hora_inicio')
        )
    else:
        agendamentos = Agendamento.objects.none()

    return render(request, 'agendamentos/meus_agendamentos.html', {'agendamentos': agendamentos})
