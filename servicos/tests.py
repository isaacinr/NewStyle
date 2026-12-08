from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from usuarios.models import Usuario

from .models import Barbeiro, Especialidade, Servico


class PermissoesServicosBarbeirosTests(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin_servicos',
            password='SenhaForte@2026',
            nome='Administrador',
            email='admin.servicos@newstyle.com',
            perfil='admin',
            is_staff=True,
        )
        self.cliente = Usuario.objects.create_user(
            username='cliente_servicos',
            password='SenhaForte@2026',
            nome='Cliente',
            email='cliente.servicos@newstyle.com',
            perfil='cliente',
        )
        usuario_barbeiro = Usuario.objects.create_user(
            username='barbeiro_servicos',
            password='SenhaForte@2026',
            nome='Barbeiro Ativo',
            email='barbeiro.servicos@newstyle.com',
            perfil='barbeiro',
        )
        self.barbeiro = Barbeiro.objects.create(
            usuario=usuario_barbeiro,
            bio='Especialista em cortes clássicos.',
            ativo=True,
        )
        usuario_barbeiro_inativo = Usuario.objects.create_user(
            username='barbeiro_inativo',
            password='SenhaForte@2026',
            nome='Barbeiro Inativo',
            email='inativo@newstyle.com',
            perfil='barbeiro',
            is_active=False,
        )
        self.barbeiro_inativo = Barbeiro.objects.create(
            usuario=usuario_barbeiro_inativo,
            ativo=False,
        )
        self.servico = Servico.objects.create(
            nome='Corte Clássico',
            descricao='Corte tradicional',
            preco=Decimal('45.00'),
            duracao_min=40,
            xp_gerado=15,
            ativo=True,
        )
        self.servico_inativo = Servico.objects.create(
            nome='Corte Antigo',
            descricao='Serviço desativado',
            preco=Decimal('30.00'),
            duracao_min=30,
            xp_gerado=10,
            ativo=False,
        )

    def test_visitante_bloqueado_nas_rotas_administrativas(self):
        urls = [
            reverse('painel_admin'),
            reverse('criar_servico'),
            reverse('editar_servico', args=[self.servico.pk]),
            reverse('excluir_servico', args=[self.servico.pk]),
            reverse('criar_barbeiro'),
            reverse('editar_barbeiro', args=[self.barbeiro.pk]),
            reverse('excluir_barbeiro', args=[self.barbeiro.pk]),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    f"{reverse('login')}?next={url}",
                )

    def test_cliente_comum_bloqueado_nas_rotas_administrativas(self):
        self.client.force_login(self.cliente)
        urls = [
            reverse('painel_admin'),
            reverse('criar_servico'),
            reverse('editar_servico', args=[self.servico.pk]),
            reverse('excluir_servico', args=[self.servico.pk]),
            reverse('criar_barbeiro'),
            reverse('editar_barbeiro', args=[self.barbeiro.pk]),
            reverse('excluir_barbeiro', args=[self.barbeiro.pk]),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(response, reverse('lista_servicos'))

    def test_usuario_perfil_admin_sem_is_staff_e_reconhecido(self):
        admin_por_perfil = Usuario.objects.create_user(
            username='admin_perfil',
            password='SenhaForte@2026',
            nome='Admin por Perfil',
            perfil='admin',
            is_staff=False,
        )
        self.client.force_login(admin_por_perfil)

        response = self.client.get(reverse('painel_admin'))

        self.assertEqual(response.status_code, 200)

    def test_lista_publica_mostra_somente_itens_ativos(self):
        response = self.client.get(reverse('lista_servicos'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Corte Clássico')
        self.assertNotContains(response, 'Corte Antigo')

        response = self.client.get(reverse('lista_barbeiros'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Barbeiro Ativo')
        self.assertNotContains(response, 'Barbeiro Inativo')

    def test_itens_inativos_sao_404_para_cliente_e_visitante(self):
        urls = [
            reverse('detalhe_servico', args=[self.servico_inativo.pk]),
            reverse('detalhe_barbeiro', args=[self.barbeiro_inativo.pk]),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 404)

        self.client.force_login(self.cliente)
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 404)

    def test_admin_visualiza_itens_inativos_e_painel(self):
        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('detalhe_servico', args=[self.servico_inativo.pk])
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            reverse('detalhe_barbeiro', args=[self.barbeiro_inativo.pk])
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse('painel_admin'))
        self.assertEqual(response.status_code, 200)

    def test_admin_cria_edita_e_desativa_servico(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse('criar_servico'),
            {
                'nome': 'Barba Completa',
                'descricao': 'Modelagem e acabamento da barba',
                'preco': '55.00',
                'duracao_min': '35',
                'xp_gerado': '20',
                'prompt_ia': 'Barba alinhada',
                'ativo': 'on',
            },
        )
        self.assertRedirects(response, reverse('lista_servicos'))
        servico = Servico.objects.get(nome='Barba Completa')
        self.assertTrue(servico.ativo)

        response = self.client.post(
            reverse('editar_servico', args=[servico.pk]),
            {
                'nome': 'Barba Premium',
                'descricao': 'Modelagem premium da barba',
                'preco': '65.00',
                'duracao_min': '45',
                'xp_gerado': '25',
                'prompt_ia': '',
                'ativo': 'on',
            },
        )
        self.assertRedirects(
            response,
            reverse('detalhe_servico', args=[servico.pk]),
        )
        servico.refresh_from_db()
        self.assertEqual(servico.nome, 'Barba Premium')
        self.assertEqual(servico.preco, Decimal('65.00'))

        confirmacao = self.client.get(
            reverse('excluir_servico', args=[servico.pk])
        )
        self.assertEqual(confirmacao.status_code, 200)

        response = self.client.post(
            reverse('excluir_servico', args=[servico.pk])
        )
        self.assertRedirects(response, reverse('lista_servicos'))
        servico.refresh_from_db()
        self.assertFalse(servico.ativo)

    def test_admin_cria_edita_e_desativa_barbeiro(self):
        self.client.force_login(self.admin)
        especialidade = Especialidade.objects.create(
            nome='Navalhado',
            descricao='Cortes com navalha',
        )

        response = self.client.post(
            reverse('criar_barbeiro'),
            {
                'nome': 'Novo Barbeiro',
                'username': 'novo_barbeiro',
                'email': 'novo.barbeiro@newstyle.com',
                'telefone': '(77) 99999-0000',
                'password': 'SenhaNova@2026',
                'password_confirm': 'SenhaNova@2026',
                'bio': 'Barbeiro especializado',
                'especialidades': [especialidade.pk],
                'ativo': 'on',
            },
        )
        self.assertRedirects(
            response,
            f"{reverse('painel_admin')}#barbeiros",
        )
        barbeiro = Barbeiro.objects.get(usuario__nome='Novo Barbeiro')
        self.assertTrue(barbeiro.ativo)
        self.assertTrue(barbeiro.usuario.is_active)
        self.assertEqual(
            barbeiro.usuario.perfil,
            'barbeiro',
        )
        self.assertTrue(
            barbeiro.especialidades.filter(pk=especialidade.pk).exists()
        )

        response = self.client.post(
            reverse('editar_barbeiro', args=[barbeiro.pk]),
            {
                'nome': 'Barbeiro Editado',
                'email': 'editado.barbeiro@newstyle.com',
                'telefone': '(77) 98888-0000',
                'bio': 'Biografia atualizada',
                'especialidades': [especialidade.pk],
                'ativo': 'on',
            },
        )
        self.assertRedirects(
            response,
            f"{reverse('painel_admin')}#barbeiros",
        )
        barbeiro.refresh_from_db()
        barbeiro.usuario.refresh_from_db()
        self.assertEqual(barbeiro.usuario.nome, 'Barbeiro Editado')
        self.assertTrue(barbeiro.usuario.is_active)

        confirmacao = self.client.get(
            reverse('excluir_barbeiro', args=[barbeiro.pk])
        )
        self.assertEqual(confirmacao.status_code, 200)

        response = self.client.post(
            reverse('excluir_barbeiro', args=[barbeiro.pk])
        )
        self.assertRedirects(
            response,
            f"{reverse('painel_admin')}#barbeiros",
        )
        barbeiro.refresh_from_db()
        barbeiro.usuario.refresh_from_db()
        self.assertFalse(barbeiro.ativo)
        self.assertFalse(barbeiro.usuario.is_active)
