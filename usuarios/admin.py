from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Cliente, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'nome', 'email', 'perfil', 'is_staff', 'is_active')
    list_filter = ('perfil', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Dados NewStyle', {'fields': ('nome', 'telefone', 'perfil')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Dados NewStyle', {'fields': ('nome', 'telefone', 'perfil')}),
    )


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('id_cliente', 'usuario', 'saldo_xp', 'nivel', 'formato_rosto')
    list_filter = ('nivel', 'formato_rosto')
    search_fields = ('usuario__nome', 'usuario__username', 'usuario__email')
