from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from fidelidade.models import MovimentacaoXP
from servicos.models import Barbeiro, Servico
from usuarios.models import Cliente, Usuario

from .models import Agendamento, ItemAgendamento


class CriarAgendamentoTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username='cliente1',
            password='senha-segura-123',
            nome='Cliente de Teste',
            perfil='cliente',
        )
        self.cliente = Cliente.objects.create(usuario=self.usuario)
        usuario_barbeiro = Usuario.objects.create_user(
            username='barbeiro1',
            password='senha-segura-123',
            nome='Barbeiro de Teste',
            perfil='barbeiro',
        )
        self.barbeiro = Barbeiro.objects.create(usuario=usuario_barbeiro)
        self.servico = Servico.objects.create(
            nome='Corte',
            descricao='Corte tradicional',
            preco=Decimal('45.00'),
            duracao_min=40,
            xp_gerado=15,
        )
        self.client.force_login(self.usuario)

    def test_cria_agendamento_com_valores_e_itens_calculados(self):
        inicio = timezone.now() + timedelta(days=2)
        response = self.client.post(
            reverse('criar_agendamento'),
            {
                'barbeiro': self.barbeiro.pk,
                'servicos': [self.servico.pk],
                'data_hora_inicio': timezone.localtime(inicio).strftime(
                    '%Y-%m-%dT%H:%M'
                ),
                'observacao': 'Preferência por tesoura',
            },
        )

        self.assertRedirects(response, reverse('meus_agendamentos'))
        agendamento = Agendamento.objects.get()
        item = ItemAgendamento.objects.get(agendamento=agendamento)
        self.assertEqual(agendamento.cliente, self.cliente)
        self.assertEqual(agendamento.valor_total, Decimal('45.00'))
        self.assertEqual(agendamento.xp_gerado, 15)
        self.assertEqual(item.preco_cobrado, Decimal('45.00'))
        self.assertEqual(item.duracao_min, 40)
        self.assertEqual(
            agendamento.data_hora_fim - agendamento.data_hora_inicio,
            timedelta(minutes=40),
        )

    def test_nao_cria_agendamento_em_intervalo_ocupado(self):
        inicio = timezone.now() + timedelta(days=2)
        Agendamento.objects.create(
            cliente=self.cliente,
            barbeiro=self.barbeiro,
            data_hora_inicio=inicio,
            data_hora_fim=inicio + timedelta(minutes=40),
            status='confirmado',
        )

        response = self.client.post(
            reverse('criar_agendamento'),
            {
                'barbeiro': self.barbeiro.pk,
                'servicos': [self.servico.pk],
                'data_hora_inicio': timezone.localtime(inicio).strftime(
                    '%Y-%m-%dT%H:%M'
                ),
                'observacao': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Esse barbeiro já possui um agendamento nesse intervalo.',
        )
        self.assertEqual(Agendamento.objects.count(), 1)

    def _criar_agendamento(self, cliente=None, status='pendente'):
        inicio = timezone.now() + timedelta(days=3)
        agendamento = Agendamento.objects.create(
            cliente=cliente or self.cliente,
            barbeiro=self.barbeiro,
            data_hora_inicio=inicio,
            data_hora_fim=inicio + timedelta(minutes=40),
            status=status,
            valor_total=Decimal('45.00'),
            xp_gerado=15,
        )
        ItemAgendamento.objects.create(
            agendamento=agendamento,
            servico=self.servico,
            preco_cobrado=self.servico.preco,
            duracao_min=self.servico.duracao_min,
        )
        return agendamento

    def test_cliente_edita_seu_agendamento_e_atualiza_itens(self):
        agendamento = self._criar_agendamento()
        inicio_atual = agendamento.data_hora_inicio

        response = self.client.post(
            reverse('editar_agendamento', args=[agendamento.pk]),
            {
                'barbeiro': self.barbeiro.pk,
                'servicos': [self.servico.pk],
                'data_hora_inicio': timezone.localtime(inicio_atual).strftime(
                    '%Y-%m-%dT%H:%M'
                ),
                'observacao': 'Atualização de horário',
            },
        )

        self.assertRedirects(response, reverse('meus_agendamentos'))
        agendamento.refresh_from_db()
        self.assertEqual(agendamento.observacao, 'Atualização de horário')
        self.assertEqual(
            agendamento.data_hora_fim - agendamento.data_hora_inicio,
            timedelta(minutes=40),
        )
        self.assertEqual(
            ItemAgendamento.objects.filter(agendamento=agendamento).count(),
            1,
        )

    def test_cliente_nao_edita_agendamento_de_outra_pessoa(self):
        outro_usuario = Usuario.objects.create_user(
            username='cliente2',
            password='senha-segura-123',
            nome='Outro Cliente',
            perfil='cliente',
        )
        outro_cliente = Cliente.objects.create(usuario=outro_usuario)
        agendamento = self._criar_agendamento(cliente=outro_cliente)

        response = self.client.get(
            reverse('editar_agendamento', args=[agendamento.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_cliente_cancela_agendamento_por_post(self):
        agendamento = self._criar_agendamento(status='confirmado')

        response = self.client.post(
            reverse('cancelar_agendamento', args=[agendamento.pk])
        )

        self.assertRedirects(response, reverse('meus_agendamentos'))
        agendamento.refresh_from_db()
        self.assertEqual(agendamento.status, 'cancelado')

    def test_cliente_exclui_agendamento_pendente_por_post(self):
        agendamento = self._criar_agendamento()

        response = self.client.post(
            reverse('excluir_agendamento', args=[agendamento.pk])
        )

        self.assertRedirects(response, reverse('meus_agendamentos'))
        self.assertFalse(Agendamento.objects.filter(pk=agendamento.pk).exists())
        self.assertFalse(ItemAgendamento.objects.exists())

    def test_cliente_visualiza_detalhes_do_proprio_agendamento(self):
        agendamento = self._criar_agendamento()

        response = self.client.get(
            reverse('detalhe_agendamento', args=[agendamento.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Agendamento #')
        self.assertContains(response, 'Barbeiro de Teste')
        self.assertContains(response, 'Corte')

    def test_lista_exibe_link_para_detalhes_do_agendamento(self):
        agendamento = self._criar_agendamento()

        response = self.client.get(reverse('meus_agendamentos'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("detalhe_agendamento", args=[agendamento.pk])}"',
        )
        self.assertContains(response, 'Ver detalhes')
        self.assertContains(response, 'Editar')
        self.assertContains(response, 'Cancelar')
        self.assertContains(response, 'Excluir')
        self.assertNotContains(response, 'table-responsive')

    def test_concluir_atendimento_credita_xp_uma_unica_vez(self):
        agendamento = self._criar_agendamento(status='confirmado')
        admin = Usuario.objects.create_user(
            username='admin1',
            password='senha-segura-123',
            nome='Administrador',
            perfil='admin',
        )
        self.client.force_login(admin)

        response = self.client.post(
            reverse('concluir_agendamento', args=[agendamento.pk])
        )
        self.assertRedirects(
            response,
            reverse('detalhe_agendamento', args=[agendamento.pk]),
        )
        agendamento.refresh_from_db()
        self.cliente.refresh_from_db()
        self.assertEqual(agendamento.status, 'concluido')
        self.assertTrue(agendamento.xp_creditado)
        self.assertEqual(self.cliente.saldo_xp, 15)
        self.assertEqual(
            MovimentacaoXP.objects.filter(agendamento=agendamento).count(),
            1,
        )

        self.client.post(reverse('concluir_agendamento', args=[agendamento.pk]))
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.saldo_xp, 15)
        self.assertEqual(
            MovimentacaoXP.objects.filter(agendamento=agendamento).count(),
            1,
        )

    def test_cliente_nao_pode_concluir_atendimento(self):
        agendamento = self._criar_agendamento()

        self.client.post(reverse('concluir_agendamento', args=[agendamento.pk]))

        agendamento.refresh_from_db()
        self.cliente.refresh_from_db()
        self.assertEqual(agendamento.status, 'pendente')
        self.assertEqual(self.cliente.saldo_xp, 0)
        self.assertFalse(MovimentacaoXP.objects.exists())
