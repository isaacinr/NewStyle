from pathlib import Path
import tempfile

from django.test import TestCase
from django.urls import reverse

from usuarios.models import Cliente, Usuario
from usuarios.management.commands.popular_banco import Command as PopularBancoCommand

from .models import MovimentacaoXP, Recompensa, Resgate


class RecompensaTests(TestCase):
    def setUp(self):
        self.admin = Usuario.objects.create_user(
            username='admin1',
            password='senha-segura-123',
            nome='Administrador',
            perfil='admin',
        )
        self.client.force_login(self.admin)
        self.dados_recompensa = {
            'nome': 'Desconto no corte',
            'descricao': 'Desconto de teste',
            'custo_xp': 50,
            'ativo': 'on',
        }

    def test_admin_cria_edita_e_desativa_recompensa(self):
        response = self.client.post(
            reverse('criar_recompensa'),
            self.dados_recompensa,
        )
        recompensa = Recompensa.objects.get()
        self.assertRedirects(
            response,
            reverse('detalhe_recompensa', args=[recompensa.pk]),
        )

        dados_atualizados = {
            **self.dados_recompensa,
            'nome': 'Desconto atualizado',
            'custo_xp': 75,
        }
        response = self.client.post(
            reverse('editar_recompensa', args=[recompensa.pk]),
            dados_atualizados,
        )
        self.assertRedirects(
            response,
            reverse('detalhe_recompensa', args=[recompensa.pk]),
        )
        recompensa.refresh_from_db()
        self.assertEqual(recompensa.nome, 'Desconto atualizado')
        self.assertEqual(recompensa.custo_xp, 75)

        response = self.client.post(
            reverse('excluir_recompensa', args=[recompensa.pk])
        )
        self.assertRedirects(response, reverse('lista_recompensas_admin'))
        recompensa.refresh_from_db()
        self.assertFalse(recompensa.ativo)

    def test_recompensa_nao_pode_ter_custo_zero(self):
        response = self.client.post(
            reverse('criar_recompensa'),
            {**self.dados_recompensa, 'custo_xp': 0},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'O custo deve ser maior que zero XP.')
        self.assertFalse(Recompensa.objects.exists())

    def test_cliente_nao_pode_acessar_gestao_de_recompensas(self):
        usuario = Usuario.objects.create_user(
            username='cliente1',
            password='senha-segura-123',
            nome='Cliente',
            perfil='cliente',
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('lista_recompensas_admin'))

        self.assertRedirects(response, reverse('lista_servicos'))

    def test_desativar_recompensa_preserva_resgate_existente(self):
        usuario = Usuario.objects.create_user(
            username='cliente1',
            password='senha-segura-123',
            nome='Cliente',
            perfil='cliente',
        )
        cliente = Cliente.objects.create(usuario=usuario)
        recompensa = Recompensa.objects.create(
            nome='Brinde',
            descricao='Brinde de teste',
            custo_xp=20,
        )
        resgate = Resgate.objects.create(
            cliente=cliente,
            recompensa=recompensa,
            xp_gasto=20,
        )

        self.client.post(reverse('excluir_recompensa', args=[recompensa.pk]))

        self.assertTrue(Resgate.objects.filter(pk=resgate.pk).exists())
        self.assertFalse(Recompensa.objects.get(pk=recompensa.pk).ativo)

    def test_cliente_resgata_recompensa_e_tem_xp_descontado(self):
        usuario = Usuario.objects.create_user(
            username='cliente2',
            password='senha-segura-123',
            nome='Cliente XP',
            perfil='cliente',
        )
        cliente = Cliente.objects.create(usuario=usuario)
        self.client.force_login(usuario)
        cliente.saldo_xp = 100
        cliente.save(update_fields=['saldo_xp'])
        recompensa = Recompensa.objects.create(
            nome='Brinde XP',
            descricao='Brinde de teste',
            custo_xp=40,
        )

        response = self.client.post(
            reverse('resgatar_recompensa', args=[recompensa.pk])
        )

        self.assertRedirects(response, reverse('clube_fidelidade'))
        cliente.refresh_from_db()
        resgate = Resgate.objects.get(cliente=cliente, recompensa=recompensa)
        movimentacao = MovimentacaoXP.objects.get(resgate=resgate)
        self.assertEqual(cliente.saldo_xp, 60)
        self.assertEqual(movimentacao.pontos, -40)

    def test_imagens_estaticas_das_recompensas_sao_importadas_e_exibidas(self):
        imagens = {
            'Cerveja Artesanal / Café Especial': 'cerveja-artesanal--cafe-especial',
            'Pomada Modeladora Matte': 'pomadamodeladoramatte',
            'Corte Grátis': 'cortedecabelo',
            'Kit Barba Completo': 'kitbarbacompleto',
        }
        comando = PopularBancoCommand()

        with tempfile.TemporaryDirectory() as raiz, tempfile.TemporaryDirectory() as media:
            base = Path(raiz)
            pasta_origem = base / 'static' / 'img' / 'fidelidade'
            pasta_origem.mkdir(parents=True)
            for slug in imagens.values():
                (pasta_origem / f'{slug}.png').write_bytes(b'conteudo de imagem de teste')

            with self.settings(BASE_DIR=base, MEDIA_ROOT=media):
                comando.handle()
                response = self.client.get(reverse('clube_fidelidade'))
                self.assertEqual(response.status_code, 200)

                for nome, slug in imagens.items():
                    recompensa = Recompensa.objects.get(nome=nome)
                    nome_imagem = recompensa.imagem.name
                    self.assertTrue(nome_imagem.endswith(f'recompensa_{slug}.png'))
                    self.assertContains(response, recompensa.imagem.url)

                    self.assertTrue(comando.importar_imagem_recompensa(recompensa, slug))
                    recompensa.refresh_from_db()
                    self.assertEqual(recompensa.imagem.name, nome_imagem)
