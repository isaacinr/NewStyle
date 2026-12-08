import base64
from decimal import Decimal
import io
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import MagicMock, patch
import urllib.error

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from servicos.models import Servico
from .management.commands.popular_banco import Command as PopularBancoCommand
from .models import Cliente, ReferenciaCorte, Usuario


def gerar_imagem_teste(nome='avatar.png'):
    """Gera uma imagem PNG válida em memória para testes de upload."""
    buffer = io.BytesIO()
    img = Image.new('RGB', (10, 10), color='gold')
    img.save(buffer, format='PNG')
    return SimpleUploadedFile(
        nome,
        buffer.getvalue(),
        content_type='image/png',
    )


class UsuarioClienteCrudTests(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin_teste',
            email='admin@newstyle.com.br',
            password='SenhaForte@2026',
            nome='Admin NewStyle',
            perfil='admin',
            is_staff=True,
        )
        self.cliente_user = Usuario.objects.create_user(
            username='cliente_teste',
            email='cliente@newstyle.com.br',
            password='SenhaForte@2026',
            nome='Carlos Cliente',
            telefone='(77) 99911-2233',
            perfil='cliente',
            is_staff=False,
        )
        self.cliente = Cliente.objects.create(
            usuario=self.cliente_user,
            saldo_xp=120,
            nivel='bronze',
            formato_rosto='oval',
        )

    def test_rotas_gerenciamento_bloqueiam_usuario_anonimo(self):
        rotas = [
            reverse('lista_usuarios'),
            reverse('criar_usuario'),
            reverse('detalhe_usuario', args=[self.cliente_user.pk]),
            reverse('editar_usuario', args=[self.cliente_user.pk]),
            reverse('excluir_usuario', args=[self.cliente_user.pk]),
        ]
        for url in rotas:
            response = self.client.get(url)
            self.assertRedirects(
                response,
                f"{reverse('login')}?next={url}",
            )

    def test_rotas_gerenciamento_bloqueiam_cliente_comum(self):
        self.client.force_login(self.cliente_user)
        rotas = [
            reverse('lista_usuarios'),
            reverse('criar_usuario'),
            reverse('detalhe_usuario', args=[self.cliente_user.pk]),
            reverse('editar_usuario', args=[self.cliente_user.pk]),
            reverse('excluir_usuario', args=[self.cliente_user.pk]),
        ]
        for url in rotas:
            response = self.client.get(url)
            self.assertRedirects(response, reverse('lista_servicos'))

    def test_admin_lista_busca_e_filtra_usuarios(self):
        self.client.force_login(self.admin)

        resp = self.client.get(reverse('lista_usuarios'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Carlos Cliente')
        self.assertContains(resp, 'Admin NewStyle')

        resp_busca = self.client.get(reverse('lista_usuarios'), {'q': 'carlos'})
        self.assertEqual(resp_busca.status_code, 200)
        self.assertContains(resp_busca, 'Carlos Cliente')
        self.assertNotContains(resp_busca, 'Admin NewStyle')

        resp_perfil = self.client.get(reverse('lista_usuarios'), {'perfil': 'admin'})
        self.assertEqual(resp_perfil.status_code, 200)
        self.assertContains(resp_perfil, 'Admin NewStyle')
        self.assertNotContains(resp_perfil, 'Carlos Cliente')

    def test_admin_cria_detalha_edita_e_exclui_usuario_cliente(self):
        self.client.force_login(self.admin)

        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                # Create
                resp_create = self.client.post(
                    reverse('criar_usuario'),
                    {
                        'nome': 'Novo Cliente CRUD',
                        'email': 'novocrud@newstyle.com.br',
                        'telefone': '(77) 98888-7777',
                        'perfil': 'cliente',
                        'is_active': 'on',
                        'password': 'SenhaNova@2026',
                        'password_confirm': 'SenhaNova@2026',
                        'data_nascimento': '1998-05-10',
                        'saldo_xp': '250',
                        'nivel': 'prata',
                        'formato_rosto': 'quadrado',
                        'foto': gerar_imagem_teste('novo.png'),
                    },
                )
                self.assertRedirects(resp_create, reverse('lista_usuarios'))

                novo_user = Usuario.objects.get(email='novocrud@newstyle.com.br')
                self.assertEqual(novo_user.nome, 'Novo Cliente CRUD')
                self.assertFalse(novo_user.is_staff)
                self.assertEqual(novo_user.cliente.saldo_xp, 250)
                self.assertEqual(novo_user.cliente.nivel, 'prata')
                self.assertEqual(novo_user.cliente.formato_rosto, 'quadrado')
                self.assertTrue(bool(novo_user.cliente.foto))

                # Detail
                resp_detail = self.client.get(
                    reverse('detalhe_usuario', args=[novo_user.pk])
                )
                self.assertEqual(resp_detail.status_code, 200)
                self.assertContains(resp_detail, 'Novo Cliente CRUD')
                self.assertContains(resp_detail, '250 XP')

                # Update sem informar nova senha (mantém senha atual e promove a admin)
                hash_anterior = novo_user.password
                resp_edit = self.client.post(
                    reverse('editar_usuario', args=[novo_user.pk]),
                    {
                        'nome': 'Cliente Editado',
                        'email': 'novocrud@newstyle.com.br',
                        'telefone': '(77) 97777-6666',
                        'perfil': 'admin',
                        'is_active': 'on',
                        'password': '',
                        'password_confirm': '',
                        'data_nascimento': '1998-05-10',
                        'saldo_xp': '400',
                        'nivel': 'ouro',
                        'formato_rosto': 'diamante',
                    },
                )
                self.assertRedirects(
                    resp_edit,
                    reverse('detalhe_usuario', args=[novo_user.pk]),
                )
                novo_user.refresh_from_db()
                novo_user.cliente.refresh_from_db()
                self.assertEqual(novo_user.nome, 'Cliente Editado')
                self.assertTrue(novo_user.is_staff)
                self.assertEqual(novo_user.password, hash_anterior)
                self.assertEqual(novo_user.cliente.saldo_xp, 400)
                self.assertEqual(novo_user.cliente.nivel, 'ouro')

                # Delete (GET confirma e POST exclui)
                resp_confirm = self.client.get(
                    reverse('excluir_usuario', args=[novo_user.pk])
                )
                self.assertEqual(resp_confirm.status_code, 200)

                resp_delete = self.client.post(
                    reverse('excluir_usuario', args=[novo_user.pk])
                )
                self.assertRedirects(resp_delete, reverse('lista_usuarios'))
                self.assertFalse(Usuario.objects.filter(pk=novo_user.pk).exists())

    def test_admin_nao_pode_excluir_propria_conta(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse('excluir_usuario', args=[self.admin.pk])
        )
        self.assertRedirects(
            response,
            reverse('detalhe_usuario', args=[self.admin.pk]),
        )
        self.assertTrue(Usuario.objects.filter(pk=self.admin.pk).exists())

    def test_cliente_edita_proprio_perfil_sem_alterar_xp_ou_privilegios(self):
        self.client.force_login(self.cliente_user)

        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                response = self.client.post(
                    reverse('editar_perfil'),
                    {
                        'nome': 'Carlos Atualizado',
                        'email': 'carlos.atualizado@newstyle.com.br',
                        'telefone': '(77) 99900-1122',
                        'data_nascimento': '1995-08-20',
                        'formato_rosto': 'redondo',
                        'foto': gerar_imagem_teste('perfil.png'),
                        # Tentativa maliciosa de elevação de privilégio / XP
                        'saldo_xp': '99999',
                        'nivel': 'diamante',
                        'perfil': 'admin',
                        'is_staff': 'on',
                        'is_superuser': 'on',
                    },
                )
                self.assertRedirects(response, reverse('perfil'))

                self.cliente_user.refresh_from_db()
                self.cliente.refresh_from_db()

                self.assertEqual(self.cliente_user.nome, 'Carlos Atualizado')
                self.assertEqual(
                    self.cliente_user.email,
                    'carlos.atualizado@newstyle.com.br',
                )
                self.assertEqual(self.cliente_user.telefone, '(77) 99900-1122')
                self.assertEqual(self.cliente.formato_rosto, 'redondo')
                self.assertTrue(bool(self.cliente.foto))

                # Campos protegidos não devem mudar
                self.assertEqual(self.cliente.saldo_xp, 120)
                self.assertEqual(self.cliente.nivel, 'bronze')
                self.assertEqual(self.cliente_user.perfil, 'cliente')
                self.assertFalse(self.cliente_user.is_staff)
                self.assertFalse(self.cliente_user.is_superuser)


class VisagismoIATests(TestCase):
    def setUp(self):
        self.cliente_user = Usuario.objects.create_user(
            username='cliente_visagismo',
            email='visagismo@newstyle.com.br',
            password='SenhaForte@2026',
            nome='Cliente Visagismo',
            perfil='cliente',
        )
        self.cliente = Cliente.objects.create(
            usuario=self.cliente_user,
            saldo_xp=100,
            nivel='bronze',
            formato_rosto='quadrado',
            curvatura_cabelo='2B',
        )
        self.servico_ia = Servico.objects.create(
            nome='Degradê Navalhado',
            descricao='Skin fade com acabamento na navalha.',
            preco=Decimal('55.00'),
            duracao_min=45,
            xp_gerado=60,
            prompt_ia='High skin fade haircut with sharp hairline.',
            ativo=True,
        )
        self.ref_quadrado_2b = ReferenciaCorte.objects.create(
            titulo='Degradê Navalhado Texturizado',
            formato_rosto='quadrado',
            curvatura_cabelo='2B',
            descricao='Skin fade com ondas definidas no topo.',
            servico=self.servico_ia,
            ativo=True,
        )
        self.ref_oval_3b = ReferenciaCorte.objects.create(
            titulo='Taper Cacheado Oval',
            formato_rosto='oval',
            curvatura_cabelo='3B',
            descricao='Cachos médios com taper lateral.',
            servico=self.servico_ia,
            ativo=True,
        )

    def test_get_visagismo_renderiza_quatro_etapas_curvaturas_1_a_4c_e_servicos_ia(self):
        response = self.client.get(reverse('visagismo_ia'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Identificação do Formato de Rosto')
        self.assertContains(response, 'Quadro Visual Comparativo de Curvatura do Fio (1 a 4C)')
        self.assertContains(response, 'Catálogo de Referências Visuais de Cortes')
        self.assertContains(response, 'Provador Virtual (IA Generativa')
        self.assertContains(response, 'Degradê Navalhado')
        self.assertContains(response, 'High skin fade haircut with sharp hairline.')
        for codigo in ['1', '2A', '2B', '2C', '3A', '3B', '3C', '4A', '4B', '4C']:
            self.assertContains(response, f'data-hair="{codigo}"')

    def test_filtragem_referencia_corte_por_rosto_e_curvatura(self):
        resp_comb = self.client.get(
            reverse('visagismo_ia'),
            {'formato': 'quadrado', 'curvatura': '2B', 'modo_filtro': 'combinado'},
        )
        self.assertEqual(resp_comb.status_code, 200)
        self.assertEqual(list(resp_comb.context['referencias']), [self.ref_quadrado_2b])

        resp_rosto = self.client.get(
            reverse('visagismo_ia'),
            {'formato': 'oval', 'curvatura': '2B', 'modo_filtro': 'rosto'},
        )
        self.assertEqual(resp_rosto.status_code, 200)
        self.assertEqual(list(resp_rosto.context['referencias']), [self.ref_oval_3b])

        resp_curv = self.client.get(
            reverse('visagismo_ia'),
            {'formato': 'quadrado', 'curvatura': '3B', 'modo_filtro': 'curvatura'},
        )
        self.assertEqual(resp_curv.status_code, 200)
        self.assertEqual(list(resp_curv.context['referencias']), [self.ref_oval_3b])

        resp_todos = self.client.get(
            reverse('visagismo_ia'),
            {'formato': 'quadrado', 'curvatura': '2B', 'modo_filtro': 'todos'},
        )
        self.assertEqual(resp_todos.status_code, 200)
        self.assertEqual(len(resp_todos.context['referencias']), 2)

    def test_cliente_logado_pre_seleciona_formato_e_curvatura_salvos(self):
        self.client.force_login(self.cliente_user)
        response = self.client.get(reverse('visagismo_ia'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Rosto no perfil: Quadrado')
        self.assertContains(response, 'Curvatura no perfil: 2B')
        self.assertContains(
            response,
            '<input type="hidden" name="formato_rosto" id="input-formato-rosto" value="quadrado">',
            html=True,
        )
        self.assertContains(
            response,
            '<input type="hidden" name="curvatura_cabelo" id="input-curvatura-cabelo" value="2B">',
            html=True,
        )

    def test_cliente_logado_salva_formato_e_curvatura_juntos_via_post(self):
        self.client.force_login(self.cliente_user)
        response = self.client.post(
            reverse('visagismo_ia'),
            {'formato_rosto': 'diamante', 'curvatura_cabelo': '4B'},
        )

        self.assertRedirects(response, reverse('visagismo_ia'))
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.formato_rosto, 'diamante')
        self.assertEqual(self.cliente.curvatura_cabelo, '4B')

    def test_post_formato_ou_curvatura_invalido_nao_altera_banco(self):
        self.client.force_login(self.cliente_user)
        response = self.client.post(
            reverse('visagismo_ia'),
            {'formato_rosto': 'hexagonal_invalido', 'curvatura_cabelo': '2B'},
            follow=True,
        )
        self.assertRedirects(response, reverse('visagismo_ia'))
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.formato_rosto, 'quadrado')
        self.assertContains(response, 'Formato de rosto inválido')

        resp_curv_inv = self.client.post(
            reverse('visagismo_ia'),
            {'formato_rosto': 'oval', 'curvatura_cabelo': '9Z'},
            follow=True,
        )
        self.assertRedirects(resp_curv_inv, reverse('visagismo_ia'))
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.curvatura_cabelo, '2B')
        self.assertContains(resp_curv_inv, 'Curvatura de cabelo inválida')

    def test_post_visagismo_anonimo_redireciona_para_login(self):
        url = reverse('visagismo_ia')
        response = self.client.post(url, {'formato_rosto': 'oval', 'curvatura_cabelo': '1'})

        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_simular_provador_ia_bloqueia_usuario_anonimo(self):
        url = reverse('simular_provador_ia')
        response = self.client.post(
            url,
            {'foto_cliente': gerar_imagem_teste('selfie.png')},
        )
        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_simular_provador_ia_rejeita_arquivo_invalido(self):
        self.client.force_login(self.cliente_user)
        arquivo_falso = SimpleUploadedFile(
            'malicioso.txt',
            b'nao-e-uma-imagem',
            content_type='text/plain',
        )
        response = self.client.post(
            reverse('simular_provador_ia'),
            {'foto_cliente': arquivo_falso},
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()['ok'])

    def test_simular_provador_ia_exige_imagem(self):
        self.client.force_login(self.cliente_user)
        response = self.client.post(
            reverse('simular_provador_ia'),
            {'formato_rosto': 'oval', 'curvatura_cabelo': '2B'},
        )
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['ok'])

    @override_settings(GEMINI_API_KEY='')
    def test_simular_provador_ia_fallback_sem_api_key(self):
        self.client.force_login(self.cliente_user)
        with patch.dict(os.environ, {'GEMINI_API_KEY': ''}, clear=False):
            response = self.client.post(
                reverse('simular_provador_ia'),
                {
                    'foto_cliente': gerar_imagem_teste('selfie.png'),
                    'referencia_id': self.ref_quadrado_2b.pk,
                    'servico_id': self.servico_ia.pk,
                    'formato_rosto': 'quadrado',
                    'curvatura_cabelo': '2B',
                },
            )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['ok'])
        self.assertEqual(data['modo'], 'simulacao_assistida')
        self.assertIn('Degradê Navalhado Texturizado', data['prompt_utilizado'])
        self.assertIn('GEMINI_API_KEY', data['mensagem'])

    @override_settings(GEMINI_API_KEY='chave-teste-gemini')
    def test_simular_provador_ia_retorna_consultoria_mockada_quando_gemini_responde(self):
        self.client.force_login(self.cliente_user)
        parecer_texto = (
            '1) Análise de Proporções Faciais: Rosto quadrado equilibrado.\n'
            '2) Adaptação do Corte & Barba: Degradê navalhado suaviza a mandíbula.\n'
            '3) Dica de Finalização: Use spray salino para destacar ondas 2B.'
        )
        payload_gemini = json.dumps({
            'candidates': [{
                'content': {
                    'parts': [{'text': parecer_texto}]
                }
            }]
        }).encode('utf-8')

        mock_resp = MagicMock()
        mock_resp.read.return_value = payload_gemini
        mock_resp.__enter__.return_value = mock_resp
        mock_resp.__exit__.return_value = False

        with patch.dict(os.environ, {'GEMINI_API_KEY': 'chave-teste-gemini'}, clear=False):
            with patch('usuarios.views.urllib.request.urlopen', return_value=mock_resp) as mocked_open:
                response = self.client.post(
                    reverse('simular_provador_ia'),
                    {
                        'foto_cliente': gerar_imagem_teste('selfie.png'),
                        'referencia_id': self.ref_quadrado_2b.pk,
                        'servico_id': self.servico_ia.pk,
                        'formato_rosto': 'quadrado',
                        'curvatura_cabelo': '2B',
                    },
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(mocked_open.call_count, 1)
        req_enviado = mocked_open.call_args[0][0]
        self.assertIn('gemini-3.5-flash-lite:generateContent', req_enviado.full_url)
        data = response.json()
        self.assertTrue(data['ok'])
        self.assertEqual(data['modo'], 'consultoria_ia')
        self.assertEqual(data['parecer_ia'], parecer_texto)
        self.assertIn('High skin fade haircut', data['prompt_utilizado'])

    @override_settings(GEMINI_API_KEY='chave-teste-gemini')
    def test_simular_provador_ia_fallback_assistido_quando_gemini_falha(self):
        self.client.force_login(self.cliente_user)

        def fake_urlopen(req, timeout=25):
            raise urllib.error.HTTPError(
                req.full_url,
                429,
                'Too Many Requests',
                {},
                io.BytesIO(b'{"error": {"message": "Quota exceeded"}}'),
            )

        with patch.dict(os.environ, {'GEMINI_API_KEY': 'chave-teste-gemini'}, clear=False):
            with patch('usuarios.views.urllib.request.urlopen', side_effect=fake_urlopen):
                with self.assertLogs('usuarios.views', level='WARNING') as cm:
                    response = self.client.post(
                        reverse('simular_provador_ia'),
                        {
                            'foto_cliente': gerar_imagem_teste('selfie.png'),
                            'referencia_id': self.ref_quadrado_2b.pk,
                            'servico_id': self.servico_ia.pk,
                            'formato_rosto': 'quadrado',
                            'curvatura_cabelo': '2B',
                        },
                    )

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['ok'])
        self.assertEqual(data['modo'], 'simulacao_assistida')
        self.assertTrue(any('429' in log and 'Quota exceeded' in log for log in cm.output))

    def test_importacao_dinamica_referencias_pasta(self):
        servico_social = Servico.objects.create(
            nome='Corte Social',
            descricao='Corte clássico na tesoura.',
            preco=Decimal('40.00'),
            duracao_min=30,
            xp_gerado=40,
            ativo=True,
        )
        cmd = PopularBancoCommand()

        with tempfile.TemporaryDirectory() as tmp_dir, tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                pasta = Path(tmp_dir)
                img_bytes = gerar_imagem_teste('ref.png').read()

                (pasta / 'oval_1_corte-social-classico.png').write_bytes(img_bytes)
                (pasta / 'triangular_4a_fade-nudred.jpg').write_bytes(img_bytes)
                # Arquivo fora do padrão deve ser ignorado com segurança
                (pasta / 'arquivo_invalido.png').write_bytes(img_bytes)
                (pasta / 'README.md').write_text('# Ignorar', encoding='utf-8')

                qtd = cmd.importar_referencias_pasta(
                    [servico_social, self.servico_ia],
                    referencias_dir=pasta,
                )
                self.assertEqual(qtd, 2)

                ref_social = ReferenciaCorte.objects.get(titulo='Corte Social Classico')
                self.assertEqual(ref_social.formato_rosto, 'oval')
                self.assertEqual(ref_social.curvatura_cabelo, '1')
                self.assertEqual(ref_social.servico, servico_social)
                self.assertTrue(bool(ref_social.imagem))

                ref_fade = ReferenciaCorte.objects.get(titulo='Fade Nudred')
                self.assertEqual(ref_fade.formato_rosto, 'triangular')
                self.assertEqual(ref_fade.curvatura_cabelo, '4A')
                self.assertEqual(ref_fade.servico, self.servico_ia)
                self.assertTrue(bool(ref_fade.imagem))

                # Reexecução mantém idempotência
                qtd_2 = cmd.importar_referencias_pasta(
                    [servico_social, self.servico_ia],
                    referencias_dir=pasta,
                )
                self.assertEqual(qtd_2, 2)
                self.assertEqual(
                    ReferenciaCorte.objects.filter(titulo='Corte Social Classico').count(),
                    1,
                )