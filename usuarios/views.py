from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from agendamentos.models import Agendamento
from fidelidade.models import MovimentacaoXP, Resgate
from servicos.models import Servico
from .forms import CadastroClienteForm
from .models import Usuario


def visagismo_ia(request):
    """Renderiza a página de consultoria de visagismo e provador virtual com IA."""
    servicos_ia = (
        Servico.objects.filter(ativo=True)
        .exclude(prompt_ia__isnull=True)
        .exclude(prompt_ia='')
        .order_by('id_servico')
    )
    return render(request, 'usuarios/visagismo_ia.html', {'servicos_ia': servicos_ia})


def login_view(request):
    """Autentica o usuário por username ou e-mail e inicia a sessão.

    Usuários já autenticados são redirecionados para a página inicial.
    Após autenticação bem-sucedida, respeita o parâmetro ``next`` apenas
    quando ele aponta para um destino seguro do mesmo host.
    """
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.POST.get('next') or request.GET.get('next', '')
    identificador = ''

    if request.method == 'POST':
        identificador = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = None
        if identificador and password:
            # Tenta autenticar diretamente pelo username informado
            user = authenticate(request, username=identificador, password=password)

            # Caso não encontre pelo username, tenta resolver o usuário pelo e-mail
            if user is None:
                usuario_por_email = Usuario.objects.filter(
                    email__iexact=identificador
                ).first()
                if usuario_por_email is not None:
                    user = authenticate(
                        request,
                        username=usuario_por_email.username,
                        password=password,
                    )

        if user is not None and user.is_active:
            login(request, user)
            nome_exibicao = user.nome or user.username
            messages.success(request, f'Bem-vindo(a), {nome_exibicao}!')

            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('home')

        messages.error(
            request,
            'Usuário/e-mail ou senha inválidos, ou conta inativa.',
        )

    context = {
        'next': next_url,
        'username': identificador,
    }
    return render(request, 'usuarios/login.html', context)


def cadastro_view(request):
    """Cadastra um novo cliente, cria o perfil Cliente vinculado e inicia a sessão.

    Usuários já autenticados são redirecionados para a página inicial.
    O perfil criado é sempre ``cliente`` (nunca aceito do formulário).
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CadastroClienteForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(
                request,
                usuario,
                backend='django.contrib.auth.backends.ModelBackend',
            )
            messages.success(
                request,
                f'Conta criada com sucesso! Bem-vindo(a), {usuario.nome}!',
            )
            return redirect('home')
    else:
        form = CadastroClienteForm()

    return render(request, 'usuarios/cadastro.html', {'form': form})

        if Usuario.objects.filter(username__iexact=username).exists():
            messages.error(request, 'Este nome de usuário já está em uso.')
            return render(
                request,
                'usuarios/cadastro.html',
                {'form_data': form_data, 'formatos_rosto': Cliente.FORMATO_ROSTO_CHOICES},
            )

        if Usuario.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Já existe uma conta cadastrada com este e-mail.')
            return render(
                request,
                'usuarios/cadastro.html',
                {'form_data': form_data, 'formatos_rosto': Cliente.FORMATO_ROSTO_CHOICES},
            )

        if formato_rosto and formato_rosto not in formatos_validos:
            formato_rosto = ''

        with transaction.atomic():
            user = Usuario.objects.create_user(
                username=username,
                email=email,
                password=password,
                nome=nome,
                telefone=telefone or None,
                perfil='cliente',
            )
            Cliente.objects.create(
                usuario=user,
                formato_rosto=formato_rosto or None,
            )

        login(request, user)
        messages.success(request, 'Cadastro realizado com sucesso! Bem-vindo(a) à NewStyle.')
        return redirect('home')

    return render(
        request,
        'usuarios/cadastro.html',
        {'formatos_rosto': Cliente.FORMATO_ROSTO_CHOICES},
    )


@login_required
def perfil_view(request):
    """Renderiza a página de perfil do usuário autenticado e seu saldo de XP."""
    cliente = getattr(request.user, 'cliente', None)
    resgates = (
        Resgate.objects.filter(cliente=cliente)
        .select_related('recompensa')
        .order_by('-data_resgate')[:5]
        if cliente
        else Resgate.objects.none()
    )
    movimentacoes = (
        MovimentacaoXP.objects.filter(cliente=cliente).order_by('-criado_em')[:5]
        if cliente
        else MovimentacaoXP.objects.none()
    )
    total_agendamentos = Agendamento.objects.filter(cliente=cliente).count() if cliente else 0

    context = {
        'cliente': cliente,
        'resgates': resgates,
        'movimentacoes': movimentacoes,
        'total_agendamentos': total_agendamentos,
    }
    return render(request, 'usuarios/perfil.html', context)


@login_required
def painel_admin_view(request):
    """Painel administrativo interno restrito a membros da equipe (is_staff)."""
    if not request.user.is_staff:
        messages.error(request, 'Acesso restrito: apenas administradores podem acessar esta página.')
        return redirect('home')

    context = {
        'total_usuarios': Usuario.objects.count(),
        'total_clientes': Cliente.objects.count(),
        'total_barbeiros': Barbeiro.objects.filter(ativo=True).count(),
        'total_servicos': Servico.objects.filter(ativo=True).count(),
        'total_agendamentos': Agendamento.objects.count(),
        'total_recompensas': Recompensa.objects.filter(ativo=True).count(),
    }
    return render(request, 'usuarios/painel_admin.html', context)


def logout_view(request):
    """Encerra a sessão do usuário e redireciona para a página inicial."""
    logout(request)
    messages.info(request, 'Você saiu da sua conta.')
    return redirect('home')
