from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from agendamentos.models import Agendamento
from fidelidade.models import MovimentacaoXP, Resgate
from servicos.decorators import admin_required
from servicos.models import Servico
from .forms import (
    AdminUsuarioClienteForm,
    CadastroClienteForm,
    EditarPerfilClienteForm,
)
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


def logout_view(request):
    """Encerra a sessão do usuário e redireciona para a página inicial."""
    logout(request)
    messages.info(request, 'Você saiu da sua conta.')
    return redirect('home')


@login_required
def editar_perfil_view(request):
    """Permite ao cliente autenticado editar seus próprios dados pessoais."""
    if request.method == 'POST':
        form = EditarPerfilClienteForm(
            request.POST,
            request.FILES,
            usuario=request.user,
        )
        if form.is_valid():
            form.save()
            messages.success(request, 'Seu perfil foi atualizado com sucesso!')
            return redirect('perfil')
    else:
        form = EditarPerfilClienteForm(usuario=request.user)

    context = {
        'form': form,
        'cliente': getattr(request.user, 'cliente', None),
    }
    return render(request, 'usuarios/editar_perfil.html', context)


@admin_required
def lista_usuarios_view(request):
    """Lista e filtra todos os usuários/clientes (acesso restrito a administradores)."""
    q = request.GET.get('q', '').strip()
    perfil_filtro = request.GET.get('perfil', '').strip()

    usuarios = Usuario.objects.select_related('cliente').order_by('-date_joined')
    if q:
        usuarios = usuarios.filter(
            Q(nome__icontains=q)
            | Q(email__icontains=q)
            | Q(username__icontains=q)
        )
    if perfil_filtro in {codigo for codigo, _ in Usuario.PERFIL_CHOICES}:
        usuarios = usuarios.filter(perfil=perfil_filtro)
    else:
        perfil_filtro = ''

    context = {
        'usuarios': usuarios,
        'q': q,
        'perfil_filtro': perfil_filtro,
        'perfis_choices': Usuario.PERFIL_CHOICES,
        'total_usuarios': Usuario.objects.count(),
        'total_clientes': Usuario.objects.filter(perfil='cliente').count(),
        'total_barbeiros': Usuario.objects.filter(perfil='barbeiro').count(),
        'total_admins': Usuario.objects.filter(perfil='admin').count(),
    }
    return render(request, 'usuarios/lista_usuarios.html', context)


@admin_required
def detalhe_usuario_view(request, pk):
    """Exibe os detalhes completos de um usuário e seu histórico (acesso admin)."""
    usuario_alvo = get_object_or_404(
        Usuario.objects.select_related('cliente'),
        pk=pk,
    )
    cliente = getattr(usuario_alvo, 'cliente', None)

    if cliente is not None:
        agendamentos = (
            Agendamento.objects.filter(cliente=cliente)
            .select_related('barbeiro__usuario')
            .prefetch_related('servicos')
            .order_by('-data_hora_inicio')[:10]
        )
        resgates = (
            Resgate.objects.filter(cliente=cliente)
            .select_related('recompensa')
            .order_by('-data_resgate')[:10]
        )
        movimentacoes = (
            MovimentacaoXP.objects.filter(cliente=cliente)
            .order_by('-criado_em')[:10]
        )
    else:
        agendamentos = Agendamento.objects.none()
        resgates = Resgate.objects.none()
        movimentacoes = MovimentacaoXP.objects.none()

    context = {
        'usuario_alvo': usuario_alvo,
        'cliente': cliente,
        'agendamentos': agendamentos,
        'resgates': resgates,
        'movimentacoes': movimentacoes,
    }
    return render(request, 'usuarios/detalhe_usuario.html', context)


@admin_required
def criar_usuario_view(request):
    """Cria um novo usuário/cliente pela Central do Administrador."""
    if request.method == 'POST':
        form = AdminUsuarioClienteForm(request.POST, request.FILES)
        if form.is_valid():
            usuario = form.save()
            messages.success(
                request,
                f'Usuário "{usuario.nome or usuario.username}" criado com sucesso.',
            )
            return redirect('lista_usuarios')
    else:
        form = AdminUsuarioClienteForm()

    context = {
        'form': form,
        'usuario_alvo': None,
        'titulo': 'Novo Usuário / Cliente',
        'subtitulo': 'Cadastrar nova conta na plataforma NewStyle',
        'texto_botao': 'Salvar Usuário',
    }
    return render(request, 'usuarios/form_usuario.html', context)


@admin_required
def editar_usuario_view(request, pk):
    """Edita um usuário e seu perfil Cliente vinculado (acesso admin)."""
    usuario_alvo = get_object_or_404(
        Usuario.objects.select_related('cliente'),
        pk=pk,
    )

    if request.method == 'POST':
        form = AdminUsuarioClienteForm(
            request.POST,
            request.FILES,
            instance=usuario_alvo,
        )
        if form.is_valid():
            usuario = form.save()
            messages.success(
                request,
                f'Dados de "{usuario.nome or usuario.username}" atualizados com sucesso.',
            )
            return redirect('detalhe_usuario', pk=usuario.pk)
    else:
        form = AdminUsuarioClienteForm(instance=usuario_alvo)

    context = {
        'form': form,
        'usuario_alvo': usuario_alvo,
        'titulo': 'Editar Usuário / Cliente',
        'subtitulo': f'Atualizar informações de "{usuario_alvo.nome or usuario_alvo.username}"',
        'texto_botao': 'Salvar Alterações',
    }
    return render(request, 'usuarios/form_usuario.html', context)


@admin_required
def excluir_usuario_view(request, pk):
    """Confirma e executa a exclusão de um usuário (bloqueia autoexclusão)."""
    usuario_alvo = get_object_or_404(
        Usuario.objects.select_related('cliente'),
        pk=pk,
    )

    if request.method == 'POST':
        if usuario_alvo.pk == request.user.pk:
            messages.error(
                request,
                'Não é possível excluir sua própria conta enquanto estiver logado.',
            )
            return redirect('detalhe_usuario', pk=usuario_alvo.pk)

        nome_exibicao = usuario_alvo.nome or usuario_alvo.username
        usuario_alvo.delete()
        messages.success(
            request,
            f'Usuário "{nome_exibicao}" excluído com sucesso.',
        )
        return redirect('lista_usuarios')

    return render(
        request,
        'usuarios/confirmar_exclusao_usuario.html',
        {'usuario_alvo': usuario_alvo},
    )
