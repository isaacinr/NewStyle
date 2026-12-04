"""Decorators e funções auxiliares de permissão para o app de serviços."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.urls import reverse


def is_admin_user(user):
    """Retorna True se o usuário estiver autenticado e for administrador.

    Um usuário é considerado administrador quando possui ``is_staff=True``
    ou ``perfil='admin'``.
    """
    return bool(
        user
        and user.is_authenticated
        and (user.is_staff or getattr(user, 'perfil', None) == 'admin')
    )


def admin_required(view_func):
    """Restringe uma view baseada em função apenas para administradores.

    - Usuário não autenticado é redirecionado para a página de login
      preservando a URL de destino no parâmetro ``next``.
    - Usuário autenticado sem permissão administrativa é redirecionado
      para a lista de serviços com uma mensagem de erro.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(
                request.get_full_path(),
                login_url=reverse('login'),
            )
        if not is_admin_user(request.user):
            messages.error(
                request,
                'Você não tem permissão para realizar esta ação. '
                'Acesso restrito a administradores.',
            )
            return redirect('lista_servicos')
        return view_func(request, *args, **kwargs)

    return _wrapped_view
