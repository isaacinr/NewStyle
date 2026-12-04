import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from usuarios.models import Cliente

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
    }
    return render(request, 'fidelidade/clube_fidelidade.html', context)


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
