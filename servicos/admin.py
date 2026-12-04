"""Configuração do Django Admin para serviços, especialidades e equipe."""

from django.contrib import admin
from django.utils.html import format_html

from .models import (
    Barbeiro,
    BarbeiroEspecialidade,
    DisponibilidadeBarbeiro,
    Especialidade,
    Servico,
)


@admin.register(Especialidade)
class EspecialidadeAdmin(admin.ModelAdmin):
    """Admin para o cadastro de especialidades dos barbeiros."""

    list_display = ('id_especialidade', 'nome')
    search_fields = ('nome',)


class BarbeiroEspecialidadeInline(admin.TabularInline):
    """Inline para vincular especialidades diretamente na tela do barbeiro."""

    model = BarbeiroEspecialidade
    extra = 1


class DisponibilidadeBarbeiroInline(admin.TabularInline):
    """Inline para gerenciar os horários semanais diretamente na tela do barbeiro."""

    model = DisponibilidadeBarbeiro
    extra = 1


@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    """Admin de barbeiros com foto em miniatura e inlines de especialidade/horários."""

    list_display = ('miniatura_foto', 'usuario', 'ativo')
    list_display_links = ('miniatura_foto', 'usuario')
    list_filter = ('ativo',)
    search_fields = ('usuario__nome', 'usuario__username', 'usuario__email')
    readonly_fields = ('miniatura_foto',)
    inlines = [BarbeiroEspecialidadeInline, DisponibilidadeBarbeiroInline]

    def get_queryset(self, request):
        """Carrega o usuário vinculado em uma única consulta."""
        return super().get_queryset(request).select_related('usuario')

    @admin.display(description='Foto')
    def miniatura_foto(self, obj):
        """Exibe uma miniatura da foto do barbeiro, quando cadastrada."""
        if obj.foto:
            return format_html(
                '<img src="{}" alt="{}" class="admin-thumb" />',
                obj.foto.url,
                obj.usuario.nome,
            )
        return '—'


@admin.register(DisponibilidadeBarbeiro)
class DisponibilidadeBarbeiroAdmin(admin.ModelAdmin):
    """Admin independente para consulta e gestão de disponibilidades."""

    list_display = ('id_disponibilidade', 'barbeiro', 'dia_semana', 'hora_inicio', 'hora_fim')
    list_filter = ('dia_semana', 'barbeiro')

    def get_queryset(self, request):
        """Carrega barbeiro e usuário relacionados em uma única consulta."""
        return super().get_queryset(request).select_related('barbeiro', 'barbeiro__usuario')


@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    """Admin do catálogo de serviços com edição rápida de status e miniatura."""

    list_display = ('miniatura_imagem', 'nome', 'preco', 'duracao_min', 'xp_gerado', 'ativo')
    list_display_links = ('miniatura_imagem', 'nome')
    list_filter = ('ativo',)
    search_fields = ('nome', 'descricao')
    list_editable = ('ativo',)
    readonly_fields = ('miniatura_imagem',)

    @admin.display(description='Imagem')
    def miniatura_imagem(self, obj):
        """Exibe uma miniatura da imagem de exemplo do serviço, quando cadastrada."""
        if obj.imagem_exemplo:
            return format_html(
                '<img src="{}" alt="{}" class="admin-thumb" />',
                obj.imagem_exemplo.url,
                obj.nome,
            )
        return '—'
