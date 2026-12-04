from django.contrib.auth import logout
from django.shortcuts import redirect, render

from agendamentos.models import Agendamento
from fidelidade.models import MovimentacaoXP, Resgate
from servicos.models import Servico


def visagismo_ia(request):
    """Renderiza a página de consultoria de visagismo e provador virtual com IA."""
    servicos_ia = (
        Servico.objects.filter(ativo=True)
        .exclude(prompt_ia__isnull=True)
        .exclude(prompt_ia='')
        .order_by('id_servico')
    )
    return render(request, 'usuarios/visagismo_ia.html', {'servicos_ia': servicos_ia})


def login_view(request):
    """Renderiza a página de autenticação do usuário."""
    return render(request, 'usuarios/login.html')


def cadastro_view(request):
    """Renderiza a página de cadastro de novos clientes."""
    return render(request, 'usuarios/cadastro.html')


def perfil_view(request):
    """Renderiza a página de perfil do usuário e saldo de XP."""
    cliente = getattr(request.user, 'cliente', None) if request.user.is_authenticated else None
    resgates = (
        Resgate.objects.filter(cliente=cliente)
        .select_related('recompensa')
        .order_by('-data_resgate')[:5]
        if cliente
        else Resgate.objects.none()
    )
    movimentacoes = (
        MovimentacaoXP.objects.filter(cliente=cliente).order_by('-criado_em')[:5]
        if cliente
        else MovimentacaoXP.objects.none()
    )
    total_agendamentos = Agendamento.objects.filter(cliente=cliente).count() if cliente else 0

    context = {
        'cliente': cliente,
        'resgates': resgates,
        'movimentacoes': movimentacoes,
        'total_agendamentos': total_agendamentos,
    }
    return render(request, 'usuarios/perfil.html', context)


def logout_view(request):
    """Encerra a sessão do usuário e redireciona para a página inicial."""
    logout(request)
    return redirect('home')
