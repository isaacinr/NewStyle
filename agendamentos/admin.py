"""Configuração do Django Admin para agendamentos e itens agendados."""

from django.contrib import admin

from .models import Agendamento, ItemAgendamento


class ItemAgendamentoInline(admin.TabularInline):
    """Inline dos serviços incluídos no agendamento."""

    model = ItemAgendamento
    extra = 1


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    """Admin de agendamentos com filtros, hierarquia de datas e inline de itens."""

    list_display = (
        'id_agendamento',
        'cliente',
        'barbeiro',
        'data_hora_inicio',
        'status',
        'valor_total',
        'xp_gerado',
        'xp_creditado',
    )
    list_filter = ('status', 'barbeiro', 'xp_creditado')
    date_hierarchy = 'data_hora_inicio'
    search_fields = (
        'cliente__usuario__nome',
        'cliente__usuario__email',
        'barbeiro__usuario__nome',
    )
    inlines = [ItemAgendamentoInline]

    def get_queryset(self, request):
        """Otimiza a listagem carregando cliente, barbeiro e respectivos usuários."""
        return super().get_queryset(request).select_related(
            'cliente',
            'cliente__usuario',
            'barbeiro',
            'barbeiro__usuario',
        )


@admin.register(ItemAgendamento)
class ItemAgendamentoAdmin(admin.ModelAdmin):
    """Admin independente para consulta dos itens de agendamento."""

    list_display = ('id_item', 'agendamento', 'servico', 'preco_cobrado', 'duracao_min')

    def get_queryset(self, request):
        """Otimiza a listagem carregando agendamento, cliente e serviço."""
        return super().get_queryset(request).select_related(
            'agendamento',
            'agendamento__cliente',
            'agendamento__cliente__usuario',
            'servico',
        )
