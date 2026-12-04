"""Configuração do Django Admin para recompensas, resgates e movimentações XP."""

from django.contrib import admin

from .models import MovimentacaoXP, Recompensa, Resgate


@admin.register(Recompensa)
class RecompensaAdmin(admin.ModelAdmin):
    """Admin de recompensas do clube de fidelidade com edição rápida de status."""

    list_display = ('nome', 'custo_xp', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'descricao')
    list_editable = ('ativo',)


@admin.register(Resgate)
class ResgateAdmin(admin.ModelAdmin):
    """Admin de resgates com filtro por status e navegação por data."""

    list_display = (
        'id_resgate',
        'cliente',
        'recompensa',
        'xp_gasto',
        'status',
        'codigo_voucher',
        'utilizado',
        'data_resgate',
    )
    list_filter = ('status', 'utilizado')
    date_hierarchy = 'data_resgate'
    search_fields = (
        'cliente__usuario__nome',
        'cliente__usuario__email',
        'codigo_voucher',
        'recompensa__nome',
    )

    def get_queryset(self, request):
        """Carrega cliente, usuário e recompensa em uma única consulta."""
        return super().get_queryset(request).select_related(
            'cliente',
            'cliente__usuario',
            'recompensa',
        )


@admin.register(MovimentacaoXP)
class MovimentacaoXPAdmin(admin.ModelAdmin):
    """Admin do extrato de movimentações de XP."""

    list_display = ('cliente', 'tipo', 'pontos', 'criado_em')
    list_filter = ('tipo',)
    date_hierarchy = 'criado_em'
    search_fields = ('cliente__usuario__nome', 'cliente__usuario__email')

    def get_queryset(self, request):
        """Carrega cliente e referências relacionadas em uma única consulta."""
        return super().get_queryset(request).select_related(
            'cliente',
            'cliente__usuario',
            'agendamento',
            'resgate',
        )
