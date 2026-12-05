"""Views baseadas em função (FBVs) para o catálogo de serviços e barbeiros."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from agendamentos.models import Agendamento
from usuarios.models import Cliente
from .decorators import admin_required, is_admin_user
from .forms import ServicoForm
from .models import Barbeiro, Servico


def lista_servicos(request):
    """Renderiza o catálogo de serviços disponíveis.

    Visitantes e clientes visualizam apenas serviços ativos.
    Administradores visualizam todos os serviços, incluindo inativos.
    """
    is_admin = is_admin_user(request.user)
    if is_admin:
        servicos = Servico.objects.all().order_by('-ativo', 'preco')
    else:
        servicos = Servico.objects.filter(ativo=True).order_by('preco')

    context = {
        'servicos': servicos,
        'is_admin': is_admin,
    }
    return render(request, 'servicos/lista_servicos.html', context)


def detalhe_servico(request, pk):
    """Renderiza os detalhes de um serviço específico.

    Serviços inativos só são acessíveis para administradores; para os demais
    usuários retorna 404.
    """
    is_admin = is_admin_user(request.user)
    if is_admin:
        servico = get_object_or_404(Servico, pk=pk)
    else:
        servico = get_object_or_404(Servico, pk=pk, ativo=True)

    context = {
        'servico': servico,
        'is_admin': is_admin,
    }
    return render(request, 'servicos/detalhe_servico.html', context)


@admin_required
def criar_servico(request):
    """Cria um novo serviço no catálogo (acesso restrito a administradores)."""
    if request.method == 'POST':
        form = ServicoForm(request.POST, request.FILES)
        if form.is_valid():
            servico = form.save()
            messages.success(
                request,
                f'Serviço "{servico.nome}" criado com sucesso.',
            )
            return redirect('lista_servicos')
    else:
        form = ServicoForm()

    context = {
        'form': form,
        'servico': None,
        'titulo': 'Novo Serviço',
        'subtitulo': 'Cadastrar novo serviço no catálogo',
        'texto_botao': 'Salvar Serviço',
    }
    return render(request, 'servicos/form_servico.html', context)


@admin_required
def editar_servico(request, pk):
    """Edita os dados de um serviço existente (acesso restrito a administradores)."""
    servico = get_object_or_404(Servico, pk=pk)

    if request.method == 'POST':
        form = ServicoForm(request.POST, request.FILES, instance=servico)
        if form.is_valid():
            servico = form.save()
            messages.success(
                request,
                f'Serviço "{servico.nome}" atualizado com sucesso.',
            )
            return redirect('detalhe_servico', pk=servico.pk)
    else:
        form = ServicoForm(instance=servico)

    context = {
        'form': form,
        'servico': servico,
        'titulo': 'Editar Serviço',
        'subtitulo': f'Atualizar informações de "{servico.nome}"',
        'texto_botao': 'Salvar Alterações',
    }
    return render(request, 'servicos/form_servico.html', context)


@admin_required
def excluir_servico(request, pk):
    """Desativa (soft delete) um serviço sem removê-lo do banco de dados."""
    servico = get_object_or_404(Servico, pk=pk)

    if request.method == 'POST':
        servico.ativo = False
        servico.save(update_fields=['ativo'])
        messages.success(
            request,
            f'Serviço "{servico.nome}" desativado com sucesso.',
        )
        return redirect('lista_servicos')

    return render(
        request,
        'servicos/confirmar_exclusao_servico.html',
        {'servico': servico},
    )


def lista_barbeiros(request):
    """Renderiza a página da equipe de barbeiros."""
    barbeiros = (
        Barbeiro.objects.filter(ativo=True)
        .select_related('usuario')
        .prefetch_related('especialidades')
        .order_by('id_barbeiro')
    )
    return render(request, 'servicos/lista_barbeiros.html', {'barbeiros': barbeiros})


@admin_required
def painel_admin(request):
    """Renderiza a Central do Administrador com resumo numérico e atalhos."""
    context = {
        'total_servicos_ativos': Servico.objects.filter(ativo=True).count(),
        'total_barbeiros_ativos': Barbeiro.objects.filter(ativo=True).count(),
        'total_clientes': Cliente.objects.count(),
        'total_agendamentos': Agendamento.objects.count(),
        'total_agendamentos_pendentes': Agendamento.objects.filter(
            status='pendente'
        ).count(),
    }
    return render(request, 'servicos/painel_admin.html', context)
