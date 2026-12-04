from django.shortcuts import render

from .models import Recompensa, Resgate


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
