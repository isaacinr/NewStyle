import io
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Cliente, Usuario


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
