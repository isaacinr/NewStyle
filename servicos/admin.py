from django.contrib import admin

from .models import (
    Barbeiro,
    BarbeiroEspecialidade,
    DisponibilidadeBarbeiro,
    Especialidade,
    Servico,
)


@admin.register(Especialidade)
class EspecialidadeAdmin(admin.ModelAdmin):
    list_display = ('id_especialidade', 'nome')
    search_fields = ('nome',)


class BarbeiroEspecialidadeInline(admin.TabularInline):
    model = BarbeiroEspecialidade
    extra = 1


@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    list_display = ('id_barbeiro', 'usuario', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('usuario__nome', 'usuario__username')
    inlines = [BarbeiroEspecialidadeInline]


@admin.register(DisponibilidadeBarbeiro)
class DisponibilidadeBarbeiroAdmin(admin.ModelAdmin):
    list_display = ('id_disponibilidade', 'barbeiro', 'dia_semana', 'hora_inicio', 'hora_fim')
    list_filter = ('dia_semana', 'barbeiro')


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ('id_servico', 'nome', 'preco', 'duracao_min', 'xp_gerado', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'descricao')
