import base64
import json
import logging
import os
import urllib.error
import urllib.request

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from agendamentos.models import Agendamento
from fidelidade.models import MovimentacaoXP, Resgate
from servicos.decorators import admin_required
from servicos.models import Servico
from .forms import (
    AdminUsuarioClienteForm,
    CadastroClienteForm,
    EditarPerfilClienteForm,
)
from .models import Cliente, ReferenciaCorte, Usuario

logger = logging.getLogger(__name__)


FORMATOS_ROSTO_GUIA = {
    'oval': {
        'resumo': 'Proporções equilibradas, testa levemente maior que o queixo e contorno suave.',
        'testa_macas': 'Maçãs do rosto discretamente largas e contornos arredondados.',
        'mandibula_queixo': 'Mandíbula suavizada sem ângulos muito marcados.',
        'dica_espelho': 'Compare altura x largura: o comprimento do rosto é cerca de 1,5x a largura das maçãs.',
    },
    'quadrado': {
        'resumo': 'Testa, maçãs e maxilar com larguras semelhantes e mandíbula bem definida.',
        'testa_macas': 'Linha capilar reta e maçãs alinhadas verticalmente com o maxilar.',
        'mandibula_queixo': 'Ângulo mandibular reto e firme, queixo largo.',
        'dica_espelho': 'Observe os cantos do maxilar no espelho: eles formam ângulos próximos a 90°.',
    },
    'redondo': {
        'resumo': 'Altura e largura muito próximas, bochechas cheias e sem cantos angulosos.',
        'testa_macas': 'Maçãs do rosto são a região mais larga; contornos curvos.',
        'mandibula_queixo': 'Queixo curto e arredondado com transição suave.',
        'dica_espelho': 'Compare a largura das bochechas com a altura do rosto: as medidas são quase iguais.',
    },
    'triangular': {
        'resumo': 'Maxilar mais largo que a testa ou formato invertido com queixo mais estreito.',
        'testa_macas': 'Testa mais estreita em comparação ao terço inferior do rosto.',
        'mandibula_queixo': 'Linha da mandíbula larga e expressiva.',
        'dica_espelho': 'Compare a largura da testa com a linha do maxilar: o maxilar se destaca mais.',
    },
    'diamante': {
        'resumo': 'Maçãs do rosto proeminentes e largas com testa e queixo mais estreitos.',
        'testa_macas': 'Zonas laterais das maçãs bem marcadas e testa afunilada.',
        'mandibula_queixo': 'Queixo mais pontiagudo ou estreito e ângulos definidos.',
        'dica_espelho': 'Trace mentalmente um losango ligando testa, maçãs e queixo.',
    },
}

CURVATURAS_GUIA = {
    '1': {
        'grupo': 'Liso',
        'subtitulo': '1A • 1B • 1C',
        'como_identificar': 'Fio reto da raiz às pontas, sem ondas; tende a ter raiz mais oleosa e brilho alinhado.',
    },
    '2A': {
        'grupo': 'Ondulado',
        'subtitulo': 'Onda bem aberta',
        'como_identificar': 'Raiz lisa que forma ondas longas e suaves em "S" apenas do meio para as pontas.',
    },
    '2B': {
        'grupo': 'Ondulado',
        'subtitulo': 'Onda média',
        'como_identificar': 'Ondas em "S" mais perceptíveis desde próximo ao topo, com leve frizz e volume moderado.',
    },
    '2C': {
        'grupo': 'Ondulado',
        'subtitulo': 'Onda intensa',
        'como_identificar': 'Ondas bem marcadas que quase formam cachos abertos nas pontas e têm mais corpo.',
    },
    '3A': {
        'grupo': 'Cacheado',
        'subtitulo': 'Cacho largo',
        'como_identificar': 'Espirais soltas e largas (espessura aproximada de um dedo), com brilho e definição natural.',
    },
    '3B': {
        'grupo': 'Cacheado',
        'subtitulo': 'Cacho médio',
        'como_identificar': 'Cachos bem definidos em espiral fechada (espessura de um marcador), com volume equilibrado.',
    },
    '3C': {
        'grupo': 'Cacheado',
        'subtitulo': 'Cacho pequeno',
        'como_identificar': 'Molas estreitas e bem juntas (espessura de um lápis), alta densidade e encolhimento moderado.',
    },
    '4A': {
        'grupo': 'Crespo',
        'subtitulo': 'Mola fechada',
        'como_identificar': 'Cachos bem pequenos em espiral contínua e visível mesmo quando secos, com textura macia.',
    },
    '4B': {
        'grupo': 'Crespo',
        'subtitulo': 'Zigue-zague',
        'como_identificar': 'Fios dobram em ângulos em forma de "Z" mais do que em círculos, com ótimo volume estrutural.',
    },
    '4C': {
        'grupo': 'Crespo',
        'subtitulo': 'Zigue-zague denso',
        'como_identificar': 'Textura muito compacta e densa, com fator de encolhimento elevado e alta resistência para cortes geométricos.',
    },
}


def visagismo_ia(request):
    """Renderiza a consultoria de visagismo v2 e salva formato_rosto/curvatura_cabelo."""
    cliente = (
        Cliente.objects.filter(usuario=request.user).first()
        if request.user.is_authenticated
        else None
    )

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(
                request,
                'Faça login para salvar suas preferências de visagismo no perfil.',
            )
            return redirect_to_login(
                reverse('visagismo_ia'),
                login_url=reverse('login'),
            )

        if cliente is None:
            messages.error(
                request,
                'Apenas contas com perfil de cliente podem salvar preferências de visagismo.',
            )
            return redirect('visagismo_ia')

        formato_raw = request.POST.get('formato_rosto', '').strip().lower()
        curvatura_raw = request.POST.get('curvatura_cabelo', '').strip().upper()
        formatos_validos = dict(Cliente.FORMATO_ROSTO_CHOICES)
        curvaturas_validas = dict(Cliente.CURVATURA_CHOICES)

        campos_atualizados = []
        resumo_salvo = []

        if 'formato_rosto' in request.POST and formato_raw != '':
            if formato_raw not in formatos_validos:
                messages.error(
                    request,
                    'Formato de rosto inválido. Selecione uma opção válida.',
                )
                return redirect('visagismo_ia')
            cliente.formato_rosto = formato_raw
            campos_atualizados.append('formato_rosto')
            resumo_salvo.append(f'Formato "{formatos_validos[formato_raw]}"')

        if 'curvatura_cabelo' in request.POST and curvatura_raw != '':
            if curvatura_raw not in curvaturas_validas:
                messages.error(
                    request,
                    'Curvatura de cabelo inválida. Selecione uma opção de 1 a 4C.',
                )
                return redirect('visagismo_ia')
            cliente.curvatura_cabelo = curvatura_raw
            campos_atualizados.append('curvatura_cabelo')
            resumo_salvo.append(f'Curvatura "{curvaturas_validas[curvatura_raw]}"')

        if not campos_atualizados:
            messages.error(
                request,
                'Selecione um formato de rosto ou curvatura de cabelo para salvar.',
            )
            return redirect('visagismo_ia')

        cliente.save(update_fields=campos_atualizados)
        messages.success(
            request,
            f'{" e ".join(resumo_salvo)} salvo(s) no seu perfil!',
        )
        return redirect('visagismo_ia')

    todos_servicos = list(Servico.objects.filter(ativo=True).order_by('preco', 'nome'))
    servicos_ia = [
        servico
        for servico in todos_servicos
        if servico.prompt_ia and servico.prompt_ia.strip()
    ]

    formatos_rosto = [
        {
            'codigo': codigo,
            'nome': nome,
            **FORMATOS_ROSTO_GUIA[codigo],
        }
        for codigo, nome in Cliente.FORMATO_ROSTO_CHOICES
    ]

    curvaturas_guia = [
        {
            'codigo': codigo,
            'nome': nome,
            **CURVATURAS_GUIA[codigo],
        }
        for codigo, nome in Cliente.CURVATURA_CHOICES
    ]

    formato_salvo = cliente.formato_rosto if cliente and cliente.formato_rosto else ''
    curvatura_salva = cliente.curvatura_cabelo if cliente and cliente.curvatura_cabelo else ''
    formato_inicial = formato_salvo or 'oval'
    curvatura_inicial = curvatura_salva or '2B'

    # Filtros opcionais via querystring (?formato=...&curvatura=...&modo_filtro=...)
    formato_filtro = request.GET.get('formato', '').strip().lower()
    curvatura_filtro = request.GET.get('curvatura', '').strip().upper()
    modo_filtro = request.GET.get('modo_filtro', '').strip().lower()

    todas_referencias = list(
        ReferenciaCorte.objects.filter(ativo=True)
        .select_related('servico')
        .order_by('titulo')
    )
    referencias_filtradas = todas_referencias
    if modo_filtro != 'todos':
        if formato_filtro in dict(Cliente.FORMATO_ROSTO_CHOICES) and modo_filtro != 'curvatura':
            referencias_filtradas = [
                ref for ref in referencias_filtradas if ref.formato_rosto == formato_filtro
            ]
        if curvatura_filtro in dict(Cliente.CURVATURA_CHOICES) and modo_filtro != 'rosto':
            referencias_filtradas = [
                ref for ref in referencias_filtradas if ref.curvatura_cabelo == curvatura_filtro
            ]

    referencias_catalogo_json = [
        {
            'id': ref.pk,
            'titulo': ref.titulo,
            'formato_rosto': ref.formato_rosto,
            'formato_label': ref.get_formato_rosto_display(),
            'curvatura_cabelo': ref.curvatura_cabelo,
            'curvatura_label': ref.get_curvatura_cabelo_display(),
            'descricao': ref.descricao,
            'imagem_url': ref.imagem.url if ref.imagem else '',
            'servico_id': ref.servico.pk if ref.servico else None,
            'servico_nome': ref.servico.nome if ref.servico else '',
            'servico_preco': f'{ref.servico.preco:.2f}' if ref.servico else '',
            'servico_xp': ref.servico.xp_gerado if ref.servico else 0,
            'servico_prompt': ref.servico.prompt_ia if (ref.servico and ref.servico.prompt_ia) else '',
        }
        for ref in todas_referencias
    ]

    servicos_catalogo_json = [
        {
            'id': s.pk,
            'nome': s.nome,
            'descricao': s.descricao,
            'preco': f'{s.preco:.2f}',
            'duracao_min': s.duracao_min,
            'xp_gerado': s.xp_gerado,
            'prompt_ia': s.prompt_ia or '',
            'imagem_url': s.imagem_exemplo.url if s.imagem_exemplo else '',
        }
        for s in todos_servicos
    ]

    context = {
        'servicos_ia': servicos_ia,
        'todos_servicos': todos_servicos,
        'cliente': cliente,
        'formatos_rosto': formatos_rosto,
        'curvaturas_guia': curvaturas_guia,
        'formato_salvo': formato_salvo,
        'curvatura_salva': curvatura_salva,
        'formato_inicial': formato_inicial,
        'curvatura_inicial': curvatura_inicial,
        'referencias': referencias_filtradas,
        'formato_filtro': formato_filtro,
        'curvatura_filtro': curvatura_filtro,
        'modo_filtro': modo_filtro,
        'referencias_catalogo_json': referencias_catalogo_json,
        'servicos_catalogo_json': servicos_catalogo_json,
    }
    return render(request, 'usuarios/visagismo_ia.html', context)


def _chamar_gemini_imagem(api_key, prompt, cliente_bytes, cliente_mime, ref_bytes=None, ref_mime=None):
    """Chama a API REST do Gemini para edição multimodal de imagem e retorna data URI ou None."""
    parts = [
        {
            'inline_data': {
                'mime_type': cliente_mime,
                'data': base64.b64encode(cliente_bytes).decode('ascii'),
            }
        }
    ]
    if ref_bytes and ref_mime:
        parts.append(
            {
                'inline_data': {
                    'mime_type': ref_mime,
                    'data': base64.b64encode(ref_bytes).decode('ascii'),
                }
            }
        )
    parts.append({'text': prompt})

    payload = json.dumps({
        'contents': [{'parts': parts}],
        'generationConfig': {
            'responseModalities': ['TEXT', 'IMAGE'],
        },
    }).encode('utf-8')

    modelos = ['gemini-2.5-flash-image', 'gemini-2.0-flash-exp-image-generation']
    for modelo in modelos:
        endpoint = (
            f'https://generativelanguage.googleapis.com/v1beta/models/'
            f'{modelo}:generateContent?key={api_key}'
        )
        req = urllib.request.Request(
            endpoint,
            data=payload,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            err_body = e.read().decode('utf-8', errors='ignore')
            logger.warning(
                'Gemini image API HTTPError %s (%s): %s',
                e.code,
                modelo,
                err_body,
            )
            continue
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            logger.warning('Gemini image API error (%s): %s', modelo, e)
            continue

        for candidate in data.get('candidates', []):
            content = candidate.get('content', {})
            for part in content.get('parts', []):
                inline = part.get('inlineData') or part.get('inline_data')
                if inline and inline.get('data'):
                    mime = inline.get('mimeType') or inline.get('mime_type') or 'image/png'
                    return f"data:{mime};base64,{inline['data']}"
    return None


def _chamar_gemini_consultoria(
    api_key,
    formato_label,
    curvatura_label,
    corte_titulo,
    servico_nome,
    cliente_bytes,
    cliente_mime,
    ref_bytes=None,
    ref_mime=None,
):
    """Consultoria multimodal gratuita (gemini-3.5-flash-lite) gerando parecer técnico de visagismo."""
    prompt_consultoria = (
        'Você é um visagista e barbeiro especialista da barbearia NewStyle. '
        'Analise a foto do cliente enviada e elabore um parecer técnico objetivo em português do Brasil '
        'avaliando como o estilo escolhido harmoniza com o rosto e a textura capilar do cliente.\n'
        f'- Formato de rosto selecionado: {formato_label}\n'
        f'- Curvatura capilar: {curvatura_label}\n'
        f'- Corte de referência escolhido: {corte_titulo}\n'
        f'- Serviço NewStyle: {servico_nome}\n'
        'Estruture em 3 tópicos curtos: 1) Análise de Proporções Faciais; '
        '2) Adaptação do Corte & Barba; 3) Dica de Finalização para o Barbeiro e Cliente.'
    )

    parts = [
        {
            'inline_data': {
                'mime_type': cliente_mime,
                'data': base64.b64encode(cliente_bytes).decode('ascii'),
            }
        }
    ]
    if ref_bytes and ref_mime:
        parts.append(
            {
                'inline_data': {
                    'mime_type': ref_mime,
                    'data': base64.b64encode(ref_bytes).decode('ascii'),
                }
            }
        )
    parts.append({'text': prompt_consultoria})

    payload = json.dumps({
        'contents': [{'parts': parts}],
    }).encode('utf-8')

    endpoint = (
        f'https://generativelanguage.googleapis.com/v1beta/models/'
        f'gemini-3.5-flash-lite:generateContent?key={api_key}'
    )
    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='ignore')
        logger.warning(
            'Gemini consultoria API HTTPError %s (gemini-3.5-flash-lite): %s',
            e.code,
            err_body,
        )
        return None
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        logger.warning('Gemini consultoria API error (gemini-3.5-flash-lite): %s', e)
        return None

    textos = []
    for candidate in data.get('candidates', []):
        content = candidate.get('content', {})
        for part in content.get('parts', []):
            if part.get('text'):
                textos.append(part['text'].strip())
    return '\n\n'.join(textos).strip() or None


@require_POST
def simular_provador_ia(request):
    """Endpoint POST do Provador Virtual (Gemini API com fallback local seguro)."""
    foto_upload = request.FILES.get('foto_cliente')
    usar_foto_perfil = request.POST.get('usar_foto_perfil') == '1'

    cliente_bytes = None
    cliente_mime = 'image/jpeg'

    if foto_upload is not None:
        cliente_bytes = foto_upload.read()
        cliente_mime = getattr(foto_upload, 'content_type', None) or 'image/jpeg'
    elif usar_foto_perfil and request.user.is_authenticated:
        cliente = getattr(request.user, 'cliente', None)
        if cliente and cliente.foto:
            try:
                with cliente.foto.open('rb') as f:
                    cliente_bytes = f.read()
                ext = os.path.splitext(cliente.foto.name)[1].lower()
                cliente_mime = 'image/png' if ext == '.png' else 'image/jpeg'
            except OSError:
                cliente_bytes = None

    if not cliente_bytes:
        return JsonResponse(
            {
                'ok': False,
                'erro': 'Envie ou capture uma foto do rosto antes de simular o corte.',
            },
            status=400,
        )

    formato_codigo = request.POST.get('formato_rosto', 'oval').strip().lower()
    curvatura_codigo = request.POST.get('curvatura_cabelo', '2B').strip().upper()
    referencia_id = request.POST.get('referencia_id')
    servico_id = request.POST.get('servico_id')

    formato_label = dict(Cliente.FORMATO_ROSTO_CHOICES).get(formato_codigo, 'Oval')
    curvatura_label = dict(Cliente.CURVATURA_CHOICES).get(curvatura_codigo, '2B — Ondulado Definido')

    referencia = None
    if referencia_id:
        referencia = (
            ReferenciaCorte.objects.filter(pk=referencia_id, ativo=True)
            .select_related('servico')
            .first()
        )

    servico = None
    if servico_id:
        servico = Servico.objects.filter(pk=servico_id, ativo=True).first()
    elif referencia and referencia.servico:
        servico = referencia.servico

    partes_prompt = [
        'Realistic barbershop virtual hair and beard try-on.',
        'Keep the person exact facial features, eyes, skin tone, expression, and background unchanged.',
    ]
    if referencia:
        partes_prompt.append(f'Target haircut style: {referencia.titulo}. {referencia.descricao}')
    if servico and servico.prompt_ia:
        partes_prompt.append(f'Service technical styling: {servico.prompt_ia}')
    elif servico:
        partes_prompt.append(f'Service style: {servico.nome}.')
    partes_prompt.append(f'Client face shape: {formato_label}. Hair curvature: {curvatura_label}.')
    prompt_utilizado = ' '.join(partes_prompt).strip()

    api_key = (
        os.environ.get('GEMINI_API_KEY')
        or getattr(settings, 'GEMINI_API_KEY', '')
        or ''
    ).strip()

    if api_key:
        ref_bytes = None
        ref_mime = None
        if referencia and referencia.imagem:
            try:
                with referencia.imagem.open('rb') as rf:
                    ref_bytes = rf.read()
                ref_ext = os.path.splitext(referencia.imagem.name)[1].lower()
                ref_mime = 'image/png' if ref_ext == '.png' else 'image/jpeg'
            except OSError:
                ref_bytes = None

        # Chamada direta ao modelo multimodal gratuito (gemini-3.5-flash-lite)
        parecer_ia = _chamar_gemini_consultoria(
            api_key=api_key,
            formato_label=formato_label,
            curvatura_label=curvatura_label,
            corte_titulo=referencia.titulo if referencia else (servico.nome if servico else 'Corte Personalizado'),
            servico_nome=servico.nome if servico else 'Consultoria de Visagismo',
            cliente_bytes=cliente_bytes,
            cliente_mime=cliente_mime,
            ref_bytes=ref_bytes,
            ref_mime=ref_mime,
        )
        if parecer_ia:
            return JsonResponse({
                'ok': True,
                'modo': 'consultoria_ia',
                'parecer_ia': parecer_ia,
                'mensagem': (
                    'Consultoria técnica personalizada gerada pela IA Gemini (gemini-3.5-flash-lite) '
                    'com base na sua foto e no corte selecionado.'
                ),
                'prompt_utilizado': prompt_utilizado,
            })

        return JsonResponse({
            'ok': True,
            'modo': 'simulacao_assistida',
            'mensagem': (
                'Não foi possível processar a análise na API Gemini neste momento. '
                'Exibindo comparador assistido com o corte de referência selecionado.'
            ),
            'prompt_utilizado': prompt_utilizado,
        })

    return JsonResponse({
        'ok': True,
        'modo': 'simulacao_assistida',
        'mensagem': (
            'Modo demonstração local ativo — configure GEMINI_API_KEY no .env '
            'para renderização neural completa.'
        ),
        'prompt_utilizado': prompt_utilizado,
    })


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
    barbeiro = getattr(request.user, 'barbeiro', None)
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
        'barbeiro': barbeiro,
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
        'barbeiro': getattr(request.user, 'barbeiro', None),
    }
    return render(request, 'usuarios/editar_perfil.html', context)


@admin_required
def lista_usuarios_view(request):
    """Lista e filtra todos os usuários/clientes (acesso restrito a administradores)."""
    q = request.GET.get('q', '').strip()
    perfil_filtro = request.GET.get('perfil', '').strip()

    usuarios = Usuario.objects.select_related('cliente', 'barbeiro').order_by('-date_joined')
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
        Usuario.objects.select_related('cliente', 'barbeiro'),
        pk=pk,
    )
    cliente = getattr(usuario_alvo, 'cliente', None)
    barbeiro = getattr(usuario_alvo, 'barbeiro', None)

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
        'barbeiro': barbeiro,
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