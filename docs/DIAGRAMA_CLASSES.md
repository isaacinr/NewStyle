<!-- Cabeçalho Animado (Typing SVG) -->
<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Playfair+Display&weight=700&size=36&duration=3000&pause=1000&color=F59E0B&center=true&vCenter=true&width=700&height=75&lines=Diagrama+de+Classes+%E2%80%94+New+Style;Arquitetura+Relacional+%26+Entidades;Modelagem+Django+MVT" alt="Diagrama Banner" />
</div>

<!-- Badges de Modelagem -->
<div align="center">
  <img src="https://img.shields.io/badge/Apps_Django-4_M%C3%B3dulos_(13_Models)-111827?style=for-the-badge&logo=django&logoColor=10b981" alt="Apps" />
  <img src="https://img.shields.io/badge/Cardinalidades-1%3A1_%7C_1%3AN_%7C_N%3AN-111827?style=for-the-badge&logo=diagramsdotnet&logoColor=f59e0b" alt="Cardinalidades" />
  <img src="https://img.shields.io/badge/Notação-UML_%26_Relacional-111827?style=for-the-badge&logo=postgresql&logoColor=38bdf8" alt="Ferramenta" />
</div>

<br>

<div align="center">
  <a href="./README.md">⬅ Voltar ao Dev Hub</a> •
  <a href="#-visão-geral-do-diagrama">Diagrama</a> •
  <a href="#-dicionário-de-entidades">Entidades</a> •
  <a href="#-cardinalidades-e-relacionamentos">Relacionamentos</a>
</div>

---

## 📊 Visão Geral do Diagrama

<div align="center">
  <img src="./DC.png" alt="Diagrama de Classes New Style" width="100%" />
  <br><br>
  <sub><b>Autoria Conjunta:</b> Modelagem elaborada e validada colaborativamente por todos os integrantes da equipe</sub>
  <br>
  <sub>Isaac Nascimento (<code>@isaacinr</code>) • Erick Sanchez (<code>@erick-sanchezz</code>) • Vitor Pizolato (<code>@VitorP2007</code>)</sub>
</div>

---

## 🗂️ Dicionário de Entidades

### 1. App `usuarios` (Autenticação, Perfis & Visagismo)
- **`AbstractUser` (`django.contrib.auth`):** Classe base nativa do Django fornecendo `username`, `password`, `email`, `first_name`, `last_name`, `is_active`, `is_staff`, `is_superuser`, `date_joined` e `last_login`.
- **`Usuario` (`usuarios_usuario`):** Modelo customizado de autenticação (`AUTH_USER_MODEL`) herdando de `AbstractUser`, acrescido de `nome`, `telefone` e `perfil` (`cliente`, `barbeiro` ou `admin`).
- **`Cliente` (`usuarios_cliente`):** Extensão do usuário com perfil de cliente contendo `data_nascimento`, `saldo_xp`, `nivel` (`bronze`, `prata`, `ouro`), `formato_rosto`, `curvatura_cabelo` (`1` a `4C`) e `foto`.
- **`ReferenciaCorte` (`usuarios_referenciacorte`):** Catálogo visual de cortes recomendados por `formato_rosto` e `curvatura_cabelo`, com `titulo`, `imagem`, `descricao`, `ativo` e vínculo opcional a um `Servico`.

### 2. App `servicos` (Equipe, Especialidades & Catálogo)
- **`Especialidade` (`servicos_especialidade`):** Áreas de atuação técnica dos profissionais (`nome` e `descricao`).
- **`Barbeiro` (`servicos_barbeiro`):** Perfil profissional vinculado a um `Usuario`, contendo `bio`, `foto`, `ativo` e relação `N:N` com `Especialidade`.
- **`BarbeiroEspecialidade` (`servicos_barbeiroespecialidade`):** Entidade associativa (`through`) que conecta `Barbeiro` e `Especialidade` com restrição de unicidade (`unique_together`).
- **`DisponibilidadeBarbeiro` (`servicos_disponibilidadebarbeiro`):** Grade de horários de trabalho de cada barbeiro por `dia_semana`, `hora_inicio` e `hora_fim`.
- **`Servico` (`servicos_servico`):** Catálogo de serviços da barbearia (`nome`, `descricao`, `preco`, `duracao_min`, `xp_gerado`, `prompt_ia`, `imagem_exemplo` e `ativo`).

### 3. App `agendamentos` (Núcleo de Reservas)
- **`Agendamento` (`agendamentos_agendamento`):** Registro de atendimento conectando `Cliente` e `Barbeiro`, com `data_hora_inicio`, `data_hora_fim`, `status` (`pendente`, `confirmado`, `concluido`, `cancelado`), `valor_total`, `xp_gerado`, `observacao` e flag idempotente `xp_creditado`.
- **`ItemAgendamento` (`agendamentos_itemagendamento`):** Entidade associativa (`through`) entre `Agendamento` e `Servico`, armazenando o snapshot histórico de `preco_cobrado` e `duracao_min` no momento da reserva.

### 4. App `fidelidade` (Gamificação & Prêmios)
- **`Recompensa` (`fidelidade_recompensa`):** Catálogo de prêmios disponíveis para troca por pontos (`nome`, `descricao`, `custo_xp`, `imagem` e `ativo`).
- **`Resgate` (`fidelidade_resgate`):** Registro de troca realizada pelo `Cliente` de uma `Recompensa`, armazenando `data_resgate`, `xp_gasto`, `status`, `codigo_voucher` único, `utilizado` e `resgatado_em`.
- **`MovimentacaoXP` (`fidelidade_movimentacaoxp`):** Extrato auditável de pontos do `Cliente`, registrando `tipo` (`ganho` ou `resgate`), `pontos`, `criado_em` e referência ao `Agendamento` ou `Resgate` de origem.

---

## 🔗 Cardinalidades e Relacionamentos

<div align="center">
  <table>
    <thead>
      <tr>
        <th align="left">Origem</th>
        <th align="left">Destino</th>
        <th align="center">Tipo</th>
        <th align="left">Regra de Negócio</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><code>Usuario</code></td>
        <td><code>Cliente</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_1-111827?style=flat-square&logoColor=f59e0b" alt="1:1" /></td>
        <td>Uma conta de usuário com perfil cliente possui exatamente um registro de cliente (XP e visagismo).</td>
      </tr>
      <tr>
        <td><code>Usuario</code></td>
        <td><code>Barbeiro</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_1-111827?style=flat-square&logoColor=f59e0b" alt="1:1" /></td>
        <td>Uma conta de usuário com perfil barbeiro possui exatamente um perfil profissional vinculado.</td>
      </tr>
      <tr>
        <td><code>Barbeiro</code></td>
        <td><code>Especialidade</code></td>
        <td align="center"><img src="https://img.shields.io/badge/N_%3A_N-111827?style=flat-square&logoColor=10b981" alt="N:N" /></td>
        <td>Um barbeiro pode dominar várias especialidades e uma especialidade pode pertencer a vários barbeiros (via <code>BarbeiroEspecialidade</code>).</td>
      </tr>
      <tr>
        <td><code>Barbeiro</code></td>
        <td><code>DisponibilidadeBarbeiro</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=38bdf8" alt="1:N" /></td>
        <td>Cada barbeiro possui múltiplos turnos/dias configurados na sua grade de atendimento.</td>
      </tr>
      <tr>
        <td><code>Servico</code></td>
        <td><code>ReferenciaCorte</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=38bdf8" alt="1:N" /></td>
        <td>Um serviço do catálogo pode estar associado a diversas referências visuais de corte no visagismo.</td>
      </tr>
      <tr>
        <td><code>Cliente</code></td>
        <td><code>Agendamento</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=38bdf8" alt="1:N" /></td>
        <td>Um cliente pode realizar múltiplos agendamentos ao longo do tempo.</td>
      </tr>
      <tr>
        <td><code>Barbeiro</code></td>
        <td><code>Agendamento</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=38bdf8" alt="1:N" /></td>
        <td>Um barbeiro atende diversos agendamentos na sua agenda.</td>
      </tr>
      <tr>
        <td><code>Agendamento</code></td>
        <td><code>Servico</code></td>
        <td align="center"><img src="https://img.shields.io/badge/N_%3A_N-111827?style=flat-square&logoColor=10b981" alt="N:N" /></td>
        <td>Um agendamento pode combinar vários serviços e um serviço compõe vários agendamentos (via <code>ItemAgendamento</code>).</td>
      </tr>
      <tr>
        <td><code>Cliente</code></td>
        <td><code>Resgate</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=a855f7" alt="1:N" /></td>
        <td>Um cliente pode trocar seu saldo de XP por várias recompensas diferentes.</td>
      </tr>
      <tr>
        <td><code>Recompensa</code></td>
        <td><code>Resgate</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=a855f7" alt="1:N" /></td>
        <td>Uma mesma recompensa do catálogo pode ser resgatada por diversos clientes.</td>
      </tr>
      <tr>
        <td><code>Cliente</code></td>
        <td><code>MovimentacaoXP</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_N-111827?style=flat-square&logoColor=a855f7" alt="1:N" /></td>
        <td>Cada cliente possui um histórico completo de créditos (agendamentos concluídos) e débitos (resgates) de XP.</td>
      </tr>
    </tbody>
  </table>
</div>

---
