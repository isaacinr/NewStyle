from django.shortcuts import render

from servicos.models import Barbeiro, Servico


def home(request):
    """Renderiza a página inicial com serviços e barbeiros vindos do banco."""
    servicos_qs = Servico.objects.filter(ativo=True).order_by('id_servico')
    barbeiros = (
        Barbeiro.objects.filter(ativo=True)
        .select_related('usuario')
        .prefetch_related('especialidades')
        .order_by('id_barbeiro')
    )
    context = {
        'servicos': servicos_qs[:3],
        'servicos_tabela': servicos_qs,
        'barbeiros': barbeiros,
    }
    return render(request, 'home.html', context)
