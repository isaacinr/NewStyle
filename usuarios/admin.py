"""Configuração do Django Admin para o app de usuários e clientes."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Cliente, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """Admin customizado de Usuario herdando UserAdmin (hash seguro de senha)."""

    list_display = ('username', 'nome', 'email', 'perfil', 'is_staff', 'is_active')
    list_filter = ('perfil', 'is_staff', 'is_active')
    search_fields = ('username', 'nome', 'email', 'telefone')
    ordering = ('username',)

    fieldsets = UserAdmin.fieldsets + (
        ('Dados NewStyle', {'fields': ('nome', 'telefone', 'perfil')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Dados NewStyle', {'fields': ('nome', 'email', 'telefone', 'perfil')}),
    )


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    """Admin de clientes com filtro por nível e busca por nome/e-mail."""

    list_display = ('usuario', 'nivel', 'saldo_xp', 'formato_rosto')
    list_filter = ('nivel', 'formato_rosto')
    search_fields = ('usuario__nome', 'usuario__email', 'usuario__username')

    def get_queryset(self, request):
        """Carrega o usuário relacionado em uma única consulta."""
        return super().get_queryset(request).select_related('usuario')
