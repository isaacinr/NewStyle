from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render

from fidelidade.models import MovimentacaoXP
from servicos.decorators import is_admin_user
from servicos.models import Barbeiro, Servico
from usuarios.models import Cliente

from .forms import AgendamentoForm
from .models import Agendamento, ItemAgendamento


def _agendamentos_visiveis(user):
    if is_admin_user(user):
        return Agendamento.objects.all()
    cliente = getattr(user, 'cliente', None)
    if cliente is None:
        return Agendamento.objects.none()
    return Agendamento.objects.filter(cliente=cliente)


def _salvar_itens_agendamento(agendamento, dados):
    servicos = list(dados['servicos'])
    agendamento.barbeiro = dados['barbeiro']
    agendamento.data_hora_inicio = dados['data_hora_inicio']
    agendamento.data_hora_fim = dados['data_hora_fim']
    agendamento.valor_total = dados['valor_total']
    agendamento.xp_gerado = dados['xp_gerado']
    agendamento.observacao = dados['observacao']
    agendamento.save()
    ItemAgendamento.objects.filter(agendamento=agendamento).delete()
    ItemAgendamento.objects.bulk_create([
        ItemAgendamento(
            agendamento=agendamento,
            servico=servico,
            preco_cobrado=servico.preco,
            duracao_min=servico.duracao_min,
        )
        for servico in servicos
    ])


@login_required
def criar_agendamento(request):
    """Cria um agendamento para o cliente autenticado."""
    cliente = getattr(request.user, 'cliente', None)
    if cliente is None:
        messages.error(request, 'Somente clientes podem criar agendamentos.')
        return redirect('home')

    form = AgendamentoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            agendamento = Agendamento(
                cliente=cliente,
            )
            _salvar_itens_agendamento(agendamento, form.cleaned_data)

        messages.success(
            request,
            f'Agendamento #{agendamento.pk} criado com sucesso.',
        )
        return redirect('meus_agendamentos')

    barbeiros = Barbeiro.objects.filter(ativo=True).select_related('usuario')
    servicos = Servico.objects.filter(ativo=True).order_by('nome')
    return render(
        request,
        'agendamentos/criar_agendamento.html',
        {'form': form, 'barbeiros': barbeiros, 'servicos': servicos},
    )


@login_required
def meus_agendamentos(request):
    """Renderiza a agenda e histórico de agendamentos do usuário autenticado."""
    agendamentos = (
        _agendamentos_visiveis(request.user)
        .select_related('cliente__usuario', 'barbeiro__usuario')
        .prefetch_related('servicos')
        .order_by('-data_hora_inicio')
    )
    return render(
        request,
        'agendamentos/meus_agendamentos.html',
        {'agendamentos': agendamentos},
    )


@login_required
def detalhe_agendamento(request, pk):
    """Exibe os detalhes de um agendamento acessível ao usuário."""
    agendamento = get_object_or_404(
        _agendamentos_visiveis(request.user)
        .select_related('cliente__usuario', 'barbeiro__usuario')
        .prefetch_related('itemagendamento_set__servico'),
        pk=pk,
    )
    return render(
        request,
        'agendamentos/detalhe_agendamento.html',
        {'agendamento': agendamento},
    )


@login_required
def editar_agendamento(request, pk):
    """Permite editar agendamentos ainda não concluídos ou cancelados."""
    agendamento = get_object_or_404(_agendamentos_visiveis(request.user), pk=pk)
    if agendamento.status not in ['pendente', 'confirmado']:
        messages.error(request, 'Este agendamento não pode mais ser editado.')
        return redirect('meus_agendamentos')

    form = AgendamentoForm(
        request.POST or None,
        instance=agendamento,
    )
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            _salvar_itens_agendamento(agendamento, form.cleaned_data)
        messages.success(request, 'Agendamento atualizado com sucesso.')
        return redirect('meus_agendamentos')

    barbeiros = Barbeiro.objects.filter(ativo=True).select_related('usuario')
    servicos = Servico.objects.filter(ativo=True).order_by('nome')
    return render(
        request,
        'agendamentos/editar_agendamento.html',
        {
            'form': form,
            'agendamento': agendamento,
            'barbeiros': barbeiros,
            'servicos': servicos,
        },
    )


@login_required
def cancelar_agendamento(request, pk):
    """Cancela um agendamento pendente ou confirmado via POST."""
    agendamento = get_object_or_404(_agendamentos_visiveis(request.user), pk=pk)
    if request.method != 'POST':
        messages.error(request, 'Use o formulário de confirmação para cancelar.')
    elif agendamento.status not in ['pendente', 'confirmado']:
        messages.error(request, 'Este agendamento não pode ser cancelado.')
    else:
        atualizado = Agendamento.objects.filter(
            pk=agendamento.pk,
            status__in=['pendente', 'confirmado'],
        ).update(status='cancelado')
        if atualizado:
            messages.success(request, 'Agendamento cancelado com sucesso.')
        else:
            messages.error(request, 'O status mudou; atualize a página e tente novamente.')
    return redirect('meus_agendamentos')


@login_required
def excluir_agendamento(request, pk):
    """Exclui agendamentos pendentes ou já cancelados."""
    agendamento = get_object_or_404(_agendamentos_visiveis(request.user), pk=pk)
    if agendamento.status not in ['pendente', 'cancelado']:
        messages.error(
            request,
            'Para excluir este agendamento, cancele-o primeiro. '
            'Agendamentos concluídos são mantidos no histórico.',
        )
        return redirect('meus_agendamentos')

    if request.method == 'POST':
        apagados, _ = Agendamento.objects.filter(
            pk=agendamento.pk,
            status__in=['pendente', 'cancelado'],
            xp_creditado=False,
        ).delete()
        if apagados:
            messages.success(request, 'Agendamento excluído com sucesso.')
        else:
            messages.error(
                request,
                'O agendamento mudou de estado e não pôde ser excluído.',
            )
        return redirect('meus_agendamentos')

    return render(
        request,
        'agendamentos/confirmar_exclusao_agendamento.html',
        {'agendamento': agendamento},
    )


@login_required
def concluir_agendamento(request, pk):
    """Conclui um atendimento e credita o XP uma única vez para o cliente."""
    if request.method != 'POST':
        messages.error(request, 'A conclusão do atendimento deve ser enviada por formulário.')
        return redirect('meus_agendamentos')
    if not is_admin_user(request.user):
        messages.error(request, 'Somente administradores podem concluir atendimentos.')
        return redirect('meus_agendamentos')

    ja_creditado = False
    pode_concluir = False
    with transaction.atomic():
        agendamento = get_object_or_404(
            Agendamento.objects.select_for_update(),
            pk=pk,
        )
        if agendamento.xp_creditado:
            ja_creditado = True
        elif agendamento.status not in ['pendente', 'confirmado', 'concluido']:
            pass
        else:
            atualizado = Agendamento.objects.filter(
                pk=agendamento.pk,
                xp_creditado=False,
                status__in=['pendente', 'confirmado', 'concluido'],
            ).update(status='concluido', xp_creditado=True)
            if atualizado:
                Cliente.objects.filter(pk=agendamento.cliente_id).update(
                    saldo_xp=F('saldo_xp') + agendamento.xp_gerado
                )
                MovimentacaoXP.objects.create(
                    cliente_id=agendamento.cliente_id,
                    agendamento=agendamento,
                    tipo='ganho',
                    pontos=agendamento.xp_gerado,
                )
                pode_concluir = True
            else:
                agendamento.refresh_from_db()
                ja_creditado = agendamento.xp_creditado

    if ja_creditado:
        messages.info(request, 'O XP deste atendimento já foi creditado.')
    elif pode_concluir:
        messages.success(
            request,
            f'Atendimento concluído. {agendamento.xp_gerado} XP creditados ao cliente.',
        )
    else:
        messages.error(request, 'Agendamentos cancelados não podem ser concluídos.')
    return redirect('detalhe_agendamento', pk=pk)
