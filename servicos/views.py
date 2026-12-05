"""Views baseadas em função (FBVs) para o catálogo de serviços e barbeiros."""

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from agendamentos.models import Agendamento
from usuarios.models import Cliente
from .decorators import admin_required, is_admin_user
from .forms import BarbeiroCreateForm, BarbeiroEditForm, ServicoForm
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
    """Renderiza a página pública (somente leitura) da equipe de barbeiros ativos."""
    barbeiros = (
        Barbeiro.objects.filter(ativo=True)
        .select_related('usuario')
        .prefetch_related('especialidades')
        .order_by('usuario__nome')
    )
    return render(request, 'servicos/lista_barbeiros.html', {'barbeiros': barbeiros})


def detalhe_barbeiro(request, pk):
    """Renderiza o perfil público de um barbeiro.

    Barbeiros inativos só são visíveis para administradores; demais usuários
    recebem 404.
    """
    is_admin = is_admin_user(request.user)
    base_qs = (
        Barbeiro.objects.select_related('usuario')
        .prefetch_related('especialidades', 'disponibilidades')
    )
    if is_admin:
        barbeiro = get_object_or_404(base_qs, pk=pk)
    else:
        barbeiro = get_object_or_404(base_qs, pk=pk, ativo=True)

    context = {
        'barbeiro': barbeiro,
        'is_admin': is_admin,
    }
    return render(request, 'servicos/detalhe_barbeiro.html', context)


@admin_required
def criar_barbeiro(request):
    """Cadastra um novo barbeiro (e seu usuário) na equipe."""
    if request.method == 'POST':
        form = BarbeiroCreateForm(request.POST, request.FILES)
        if form.is_valid():
            barbeiro = form.save()
            messages.success(
                request,
                f'Barbeiro "{barbeiro.usuario.nome}" cadastrado com sucesso.',
            )
            return redirect(f"{reverse('painel_admin')}#barbeiros")
    else:
        form = BarbeiroCreateForm()

    context = {
        'form': form,
        'barbeiro': None,
        'titulo': 'Novo Barbeiro',
        'subtitulo': 'Cadastrar novo profissional na equipe',
        'texto_botao': 'Salvar Barbeiro',
    }
    return render(request, 'servicos/form_barbeiro.html', context)


@admin_required
def editar_barbeiro(request, pk):
    """Edita os dados de um barbeiro existente (sem alteração de senha)."""
    barbeiro = get_object_or_404(
        Barbeiro.objects.select_related('usuario').prefetch_related('especialidades'),
        pk=pk,
    )

    if request.method == 'POST':
        form = BarbeiroEditForm(request.POST, request.FILES, instance=barbeiro)
        if form.is_valid():
            barbeiro = form.save()
            messages.success(
                request,
                f'Barbeiro "{barbeiro.usuario.nome}" atualizado com sucesso.',
            )
            return redirect(f"{reverse('painel_admin')}#barbeiros")
    else:
        form = BarbeiroEditForm(instance=barbeiro)

    context = {
        'form': form,
        'barbeiro': barbeiro,
        'titulo': 'Editar Barbeiro',
        'subtitulo': f'Atualizar dados de "{barbeiro.usuario.nome}"',
        'texto_botao': 'Salvar Alterações',
    }
    return render(request, 'servicos/form_barbeiro.html', context)


@admin_required
def excluir_barbeiro(request, pk):
    """Desativa (soft delete) um barbeiro e bloqueia o acesso do usuário vinculado."""
    barbeiro = get_object_or_404(
        Barbeiro.objects.select_related('usuario').prefetch_related('especialidades'),
        pk=pk,
    )

    if request.method == 'POST':
        with transaction.atomic():
            barbeiro.ativo = False
            barbeiro.save(update_fields=['ativo'])
            barbeiro.usuario.is_active = False
            barbeiro.usuario.save(update_fields=['is_active'])

        messages.success(
            request,
            f'Barbeiro "{barbeiro.usuario.nome}" desativado com sucesso.',
        )
        return redirect(f"{reverse('painel_admin')}#barbeiros")

    return render(
        request,
        'servicos/confirmar_exclusao_barbeiro.html',
        {'barbeiro': barbeiro},
    )


@admin_required
def painel_admin(request):
    """Renderiza a Central do Administrador com resumo numérico, atalhos e gestão de barbeiros."""
    barbeiros = (
        Barbeiro.objects.all()
        .select_related('usuario')
        .prefetch_related('especialidades')
        .order_by('usuario__nome')
    )
    context = {
        'total_servicos_ativos': Servico.objects.filter(ativo=True).count(),
        'total_barbeiros_ativos': Barbeiro.objects.filter(ativo=True).count(),
        'total_clientes': Cliente.objects.count(),
        'total_agendamentos': Agendamento.objects.count(),
        'total_agendamentos_pendentes': Agendamento.objects.filter(
            status='pendente'
        ).count(),
        'barbeiros': barbeiros,
    }
    return render(request, 'servicos/painel_admin.html', context)
