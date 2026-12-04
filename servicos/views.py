from django.shortcuts import render

from .models import Barbeiro, Servico


def lista_servicos(request):
    """Renderiza o catálogo de serviços disponíveis."""
    servicos = Servico.objects.filter(ativo=True).order_by('preco')
    return render(request, 'servicos/lista_servicos.html', {'servicos': servicos})


def lista_barbeiros(request):
    """Renderiza a página da equipe de barbeiros."""
    barbeiros = (
        Barbeiro.objects.filter(ativo=True)
        .select_related('usuario')
        .prefetch_related('especialidades')
        .order_by('id_barbeiro')
    )
    return render(request, 'servicos/lista_barbeiros.html', {'barbeiros': barbeiros})
