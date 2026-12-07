from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from agendamentos.models import Agendamento, ItemAgendamento
from fidelidade.models import MovimentacaoXP, Recompensa, Resgate
from servicos.models import Barbeiro, BarbeiroEspecialidade, Especialidade, Servico
from usuarios.models import Cliente, Usuario


class Command(BaseCommand):
    help = 'Popula o banco de dados SQLite com dados iniciais realistas da barbearia NewStyle.'

    @transaction.atomic
    def handle(self, *args, **options):
        # 1. Superusuário admin
        admin_user, created = Usuario.objects.get_or_create(
            username='admin',
            defaults={
                'nome': 'Administrador NewStyle',
                'email': 'admin@newstyle.com.br',
                'telefone': '(77) 99900-0001',
                'perfil': 'admin',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()

        # 2. Clientes de teste com saldo de XP
        clientes_dados = [
            {
                'username': 'cliente1',
                'password': 'cliente123',
                'nome': 'Carlos Eduardo',
                'email': 'carlos@newstyle.com.br',
                'telefone': '(77) 99911-2233',
                'saldo_xp': 350,
                'nivel': 'prata',
                'formato_rosto': 'oval',
            },
            {
                'username': 'cliente2',
                'password': 'cliente123',
                'nome': 'Felipe Martins',
                'email': 'felipe@newstyle.com.br',
                'telefone': '(77) 99822-3344',
                'saldo_xp': 120,
                'nivel': 'bronze',
                'formato_rosto': 'quadrado',
            },
        ]

        clientes = []
        for dados in clientes_dados:
            user, u_created = Usuario.objects.get_or_create(
                username=dados['username'],
                defaults={
                    'nome': dados['nome'],
                    'email': dados['email'],
                    'telefone': dados['telefone'],
                    'perfil': 'cliente',
                },
            )
            if u_created:
                user.set_password(dados['password'])
                user.save()

            cliente, _ = Cliente.objects.get_or_create(
                usuario=user,
                defaults={
                    'saldo_xp': dados['saldo_xp'],
                    'nivel': dados['nivel'],
                    'formato_rosto': dados['formato_rosto'],
                },
            )
            clientes.append(cliente)

        # 3. Especialidades e Barbeiros
        especialidades_nomes = [
            ('Corte Clássico & Navalha', 'Cortes tradicionais com acabamento preciso na navalha.'),
            ('Degradê & Visagismo', 'Fade moderno aliado à consultoria de formato de rosto.'),
            ('Barboterapia', 'Toalha quente, óleos essenciais e alinhamento completo da barba.'),
            ('Estilo & Acabamento', 'Texturização, finalização e cuidados capilares.'),
        ]
        especialidades_map = {}
        for nome, desc in especialidades_nomes:
            esp, _ = Especialidade.objects.get_or_create(
                nome=nome,
                defaults={'descricao': desc},
            )
            especialidades_map[nome] = esp

        barbeiros_dados = [
            {
                'username': 'barbeiro_lucas',
                'nome': 'Lucas Andrade',
                'email': 'lucas@newstyle.com.br',
                'telefone': '(77) 99101-1001',
                'especialidade': 'Degradê & Visagismo',
                'bio': 'Especialista em visagismo masculino e degradês de alta precisão com 8 anos de experiência.',
            },
            {
                'username': 'barbeiro_rafael',
                'nome': 'Rafael Costa',
                'email': 'rafael@newstyle.com.br',
                'telefone': '(77) 99102-1002',
                'especialidade': 'Corte Clássico & Navalha',
                'bio': 'Referência em cortes executivos, tesoura clássica e acabamento tradicional na navalha.',
            },
            {
                'username': 'barbeiro_matheus',
                'nome': 'Matheus Silva',
                'email': 'matheus@newstyle.com.br',
                'telefone': '(77) 99103-1003',
                'especialidade': 'Barboterapia',
                'bio': 'Mestre em barboterapia com toalha quente, hidratação e desenho simétrico de barba.',
            },
            {
                'username': 'barbeiro_bruno',
                'nome': 'Bruno Oliveira',
                'email': 'bruno@newstyle.com.br',
                'telefone': '(77) 99104-1004',
                'especialidade': 'Estilo & Acabamento',
                'bio': 'Focado em tendências urbanas, texturização e consultoria personalizada de estilo.',
            },
        ]

        barbeiros = []
        for dados in barbeiros_dados:
            user, u_created = Usuario.objects.get_or_create(
                username=dados['username'],
                defaults={
                    'nome': dados['nome'],
                    'email': dados['email'],
                    'telefone': dados['telefone'],
                    'perfil': 'barbeiro',
                },
            )
            if u_created:
                user.set_password('barbeiro123')
                user.save()

            barbeiro, _ = Barbeiro.objects.get_or_create(
                usuario=user,
                defaults={'bio': dados['bio'], 'ativo': True},
            )
            BarbeiroEspecialidade.objects.get_or_create(
                barbeiro=barbeiro,
                especialidade=especialidades_map[dados['especialidade']],
            )
            barbeiros.append(barbeiro)

        # 4. Serviços
        servicos_dados = [
            {
                'nome': 'Corte Social',
                'descricao': 'Corte clássico e versátil na tesoura e máquina, ideal para o dia a dia.',
                'preco': Decimal('40.00'),
                'duracao_min': 30,
                'xp_gerado': 40,
                'prompt_ia': 'Classic neat side-part men haircut, clean tapered edges, natural texture, barbershop studio lighting.',
            },
            {
                'nome': 'Degradê Navalhado',
                'descricao': 'Skin fade com transição suave, topo texturizado e acabamento perfeito na navalha.',
                'preco': Decimal('55.00'),
                'duracao_min': 45,
                'xp_gerado': 60,
                'prompt_ia': 'High skin fade haircut with textured crop top, sharp razor hairline, realistic barbershop portrait.',
            },
            {
                'nome': 'Barboterapia Completa',
                'descricao': 'Tratamento relaxante com toalha quente, esfoliação, óleos aromáticos e navalha.',
                'preco': Decimal('50.00'),
                'duracao_min': 40,
                'xp_gerado': 50,
                'prompt_ia': 'Well-groomed sharp boxed beard trim with clean cheek lines, nourished natural shine.',
            },
            {
                'nome': 'Combo Corte + Barba',
                'descricao': 'Atendimento completo unindo corte personalizado e barboterapia com bônus de XP.',
                'preco': Decimal('90.00'),
                'duracao_min': 75,
                'xp_gerado': 110,
                'prompt_ia': 'Mid fade men haircut paired with sculpted full beard, balanced facial proportions, modern barber style.',
            },
            {
                'nome': 'Sobrancelha na Navalha',
                'descricao': 'Alinhamento natural e limpeza dos fios para valorizar a expressão do olhar.',
                'preco': Decimal('20.00'),
                'duracao_min': 15,
                'xp_gerado': 20,
                'prompt_ia': 'Clean natural masculine eyebrow shaping with subtle razor definition.',
            },
            {
                'nome': 'Hidratação Capilar',
                'descricao': 'Reconstrução e nutrição profunda para fios mais macios, fortes e brilhantes.',
                'preco': Decimal('45.00'),
                'duracao_min': 30,
                'xp_gerado': 45,
                'prompt_ia': 'Healthy hydrated shiny styled men hair with natural volume and soft texture.',
            },
        ]

        servicos = []
        for dados in servicos_dados:
            srv, _ = Servico.objects.get_or_create(
                nome=dados['nome'],
                defaults={
                    'descricao': dados['descricao'],
                    'preco': dados['preco'],
                    'duracao_min': dados['duracao_min'],
                    'xp_gerado': dados['xp_gerado'],
                    'prompt_ia': dados['prompt_ia'],
                    'ativo': True,
                },
            )
            servicos.append(srv)

        # 5. Recompensas
        recompensas_dados = [
            {
                'nome': 'Cerveja Artesanal / Café Especial',
                'descricao': 'Cortesia da casa para aproveitar enquanto aguarda ou durante seu atendimento.',
                'custo_xp': 100,
            },
            {
                'nome': 'Pomada Modeladora Matte',
                'descricao': 'Pomada de fixação média/alta com efeito seco natural para finalização diária.',
                'custo_xp': 250,
            },
            {
                'nome': 'Corte Grátis',
                'descricao': 'Voucher válido para um corte completo (Social ou Degradê) por conta da NewStyle.',
                'custo_xp': 500,
            },
            {
                'nome': 'Kit Barba Completo',
                'descricao': 'Balm hidratante, óleo para barba e pente de madeira exclusivo NewStyle.',
                'custo_xp': 800,
            },
        ]

        recompensas = []
        for dados in recompensas_dados:
            rec, _ = Recompensa.objects.get_or_create(
                nome=dados['nome'],
                defaults={
                    'descricao': dados['descricao'],
                    'custo_xp': dados['custo_xp'],
                    'ativo': True,
                },
            )
            recompensas.append(rec)

        # 6. Agendamentos de exemplo (somente se ainda não houver agendamentos)
        if not Agendamento.objects.exists():
            agora = timezone.now().replace(minute=0, second=0, microsecond=0)

            ag1 = Agendamento.objects.create(
                cliente=clientes[0],
                barbeiro=barbeiros[0],
                data_hora_inicio=agora - timedelta(days=3),
                data_hora_fim=agora - timedelta(days=3) + timedelta(minutes=75),
                status='concluido',
                valor_total=servicos[3].preco,
                xp_gerado=servicos[3].xp_gerado,
                observacao='Cliente preferiu degradê médio com acabamento na navalha.',
                xp_creditado=True,
            )
            ItemAgendamento.objects.create(
                agendamento=ag1,
                servico=servicos[3],
                preco_cobrado=servicos[3].preco,
                duracao_min=servicos[3].duracao_min,
            )
            MovimentacaoXP.objects.create(
                cliente=clientes[0],
                agendamento=ag1,
                tipo='ganho',
                pontos=servicos[3].xp_gerado,
            )

            ag2 = Agendamento.objects.create(
                cliente=clientes[0],
                barbeiro=barbeiros[2],
                data_hora_inicio=agora + timedelta(days=2, hours=2),
                data_hora_fim=agora + timedelta(days=2, hours=2, minutes=40),
                status='confirmado',
                valor_total=servicos[2].preco,
                xp_gerado=servicos[2].xp_gerado,
                observacao='Sessão de barboterapia antes de evento.',
                xp_creditado=False,
            )
            ItemAgendamento.objects.create(
                agendamento=ag2,
                servico=servicos[2],
                preco_cobrado=servicos[2].preco,
                duracao_min=servicos[2].duracao_min,
            )

            ag3 = Agendamento.objects.create(
                cliente=clientes[1],
                barbeiro=barbeiros[1],
                data_hora_inicio=agora + timedelta(days=4, hours=4),
                data_hora_fim=agora + timedelta(days=4, hours=4, minutes=45),
                status='pendente',
                valor_total=servicos[1].preco + servicos[4].preco,
                xp_gerado=servicos[1].xp_gerado + servicos[4].xp_gerado,
                observacao='Primeira visita utilizando sugestão do visagismo.',
                xp_creditado=False,
            )
            ItemAgendamento.objects.create(
                agendamento=ag3,
                servico=servicos[1],
                preco_cobrado=servicos[1].preco,
                duracao_min=servicos[1].duracao_min,
            )
            ItemAgendamento.objects.create(
                agendamento=ag3,
                servico=servicos[4],
                preco_cobrado=servicos[4].preco,
                duracao_min=servicos[4].duracao_min,
            )

        # 7. Resgate de exemplo para histórico de fidelidade
        if not Resgate.objects.exists():
            resgate = Resgate.objects.create(
                cliente=clientes[0],
                recompensa=recompensas[0],
                xp_gasto=recompensas[0].custo_xp,
                status='pendente',
                codigo_voucher='NEWSTYLE-XP100',
                utilizado=False,
            )
            MovimentacaoXP.objects.create(
                cliente=clientes[0],
                resgate=resgate,
                tipo='resgate',
                pontos=-recompensas[0].custo_xp,
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'Banco populado com sucesso! '
                f'Usuários: {Usuario.objects.count()} | '
                f'Barbeiros: {Barbeiro.objects.count()} | '
                f'Serviços: {Servico.objects.count()} | '
                f'Recompensas: {Recompensa.objects.count()} | '
                f'Agendamentos: {Agendamento.objects.count()}'
            )
        )
