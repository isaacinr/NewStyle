import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from servicos.decorators import admin_required, is_admin_user

from usuarios.models import Cliente

from .forms import RecompensaForm
from .models import MovimentacaoXP, Recompensa, Resgate


def clube_fidelidade(request):
    """Renderiza a loja de recompensas e o clube de fidelidade XP."""
    recompensas = Recompensa.objects.filter(ativo=True).order_by('custo_xp')
    cliente = getattr(request.user, 'cliente', None) if request.user.is_authenticated else None
    resgates = (
        Resgate.objects.filter(cliente=cliente)
        .select_related('recompensa')
        .order_by('-data_resgate')
        if cliente
        else Resgate.objects.none()
    )
    context = {
        'recompensas': recompensas,
        'cliente': cliente,
        'resgates': resgates,
        'is_admin': is_admin_user(request.user),
    }
    return render(request, 'fidelidade/clube_fidelidade.html', context)


def detalhe_recompensa(request, pk):
    """Exibe uma recompensa ativa, ou qualquer recompensa para administradores."""
    is_admin = is_admin_user(request.user)
    queryset = Recompensa.objects.all() if is_admin else Recompensa.objects.filter(ativo=True)
    recompensa = get_object_or_404(queryset, pk=pk)
    cliente = getattr(request.user, 'cliente', None) if request.user.is_authenticated else None
    return render(
        request,
        'fidelidade/detalhe_recompensa.html',
        {
            'recompensa': recompensa,
            'cliente': cliente,
            'is_admin': is_admin,
        },
    )


@admin_required
def lista_recompensas_admin(request):
    recompensas = Recompensa.objects.order_by('-ativo', 'nome')
    return render(
        request,
        'fidelidade/lista_recompensas_admin.html',
        {'recompensas': recompensas},
    )


@admin_required
def criar_recompensa(request):
    form = RecompensaForm(
        request.POST or None,
        request.FILES or None,
    )
    if request.method == 'POST' and form.is_valid():
        recompensa = form.save()
        messages.success(request, 'Recompensa cadastrada com sucesso.')
        return redirect('detalhe_recompensa', pk=recompensa.pk)

    return render(
        request,
        'fidelidade/form_recompensa.html',
        {
            'form': form,
            'recompensa': None,
            'titulo': 'Nova Recompensa',
            'texto_botao': 'Cadastrar Recompensa',
        },
    )


@admin_required
def editar_recompensa(request, pk):
    recompensa = get_object_or_404(Recompensa, pk=pk)
    form = RecompensaForm(
        request.POST or None,
        request.FILES or None,
        instance=recompensa,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Recompensa atualizada com sucesso.')
        return redirect('detalhe_recompensa', pk=recompensa.pk)

    return render(
        request,
        'fidelidade/form_recompensa.html',
        {
            'form': form,
            'recompensa': recompensa,
            'titulo': 'Editar Recompensa',
            'texto_botao': 'Salvar Alterações',
        },
    )


@admin_required
def excluir_recompensa(request, pk):
    """Desativa a recompensa para manter o histórico de resgates existente."""
    recompensa = get_object_or_404(Recompensa, pk=pk)
    if request.method == 'POST':
        recompensa.ativo = False
        recompensa.save(update_fields=['ativo'])
        messages.success(
            request,
            'Recompensa desativada. O histórico de resgates foi preservado.',
        )
        return redirect('lista_recompensas_admin')
    return render(
        request,
        'fidelidade/confirmar_exclusao_recompensa.html',
        {'recompensa': recompensa},
    )


@login_required
def resgatar_recompensa(request, id_recompensa):
    """Processa o resgate de uma recompensa descontando XP do cliente."""
    if request.method != 'POST':
        return redirect('clube_fidelidade')

    recompensa = get_object_or_404(Recompensa, pk=id_recompensa, ativo=True)
    cliente = getattr(request.user, 'cliente', None)

    if cliente is None:
        messages.error(request, 'Apenas perfis de clientes podem resgatar recompensas.')
        return redirect('clube_fidelidade')

    with transaction.atomic():
        cliente_locked = Cliente.objects.select_for_update().get(pk=cliente.pk)
        if cliente_locked.saldo_xp < recompensa.custo_xp:
            messages.error(
                request,
                f'Saldo insuficiente para resgatar "{recompensa.nome}". '
                f'Você possui {cliente_locked.saldo_xp} XP e precisa de {recompensa.custo_xp} XP.',
            )
            return redirect('clube_fidelidade')

        cliente_locked.saldo_xp -= recompensa.custo_xp
        cliente_locked.save(update_fields=['saldo_xp'])

        voucher = f'NS-{uuid.uuid4().hex[:8].upper()}'
        resgate = Resgate.objects.create(
            cliente=cliente_locked,
            recompensa=recompensa,
            xp_gasto=recompensa.custo_xp,
            status='pendente',
            codigo_voucher=voucher,
            utilizado=False,
        )
        MovimentacaoXP.objects.create(
            cliente=cliente_locked,
            resgate=resgate,
            tipo='resgate',
            pontos=-recompensa.custo_xp,
        )

    messages.success(
        request,
        f'Recompensa "{recompensa.nome}" resgatada com sucesso! Voucher: {voucher}',
    )
    return redirect('clube_fidelidade')
