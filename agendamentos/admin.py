from django.contrib import admin

from .models import Agendamento, ItemAgendamento


class ItemAgendamentoInline(admin.TabularInline):
    model = ItemAgendamento
    extra = 1


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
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
    list_filter = ('status', 'xp_creditado', 'barbeiro')
    search_fields = ('cliente__usuario__nome', 'barbeiro__usuario__nome')
    inlines = [ItemAgendamentoInline]


@admin.register(ItemAgendamento)
class ItemAgendamentoAdmin(admin.ModelAdmin):
    list_display = ('id_item', 'agendamento', 'servico', 'preco_cobrado', 'duracao_min')
