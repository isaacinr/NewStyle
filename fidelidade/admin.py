from django.contrib import admin

from .models import MovimentacaoXP, Recompensa, Resgate


@admin.register(Recompensa)
class RecompensaAdmin(admin.ModelAdmin):
    list_display = ('id_recompensa', 'nome', 'custo_xp', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'descricao')


@admin.register(Resgate)
class ResgateAdmin(admin.ModelAdmin):
    list_display = ('id_resgate', 'cliente', 'recompensa', 'xp_gasto', 'status', 'codigo_voucher', 'utilizado', 'data_resgate')
    list_filter = ('status', 'utilizado')
    search_fields = ('cliente__usuario__nome', 'codigo_voucher', 'recompensa__nome')


@admin.register(MovimentacaoXP)
class MovimentacaoXPAdmin(admin.ModelAdmin):
    list_display = ('id_movimentacao', 'cliente', 'tipo', 'pontos', 'criado_em')
    list_filter = ('tipo',)
