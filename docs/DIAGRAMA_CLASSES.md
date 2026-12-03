<!-- Cabeçalho Animado (Typing SVG) -->
<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Playfair+Display&weight=700&size=36&duration=3000&pause=1000&color=F59E0B&center=true&vCenter=true&width=700&height=75&lines=Diagrama+de+Classes+%E2%80%94+New+Style;Arquitetura+Relacional+%26+Entidades;Modelagem+Django+MVT" alt="Diagrama Banner" />
</div>

<!-- Badges de Modelagem -->
<div align="center">
  <img src="https://img.shields.io/badge/Apps_Django-4_M%C3%B3dulos-111827?style=for-the-badge&logo=django&logoColor=10b981" alt="Apps" />
  <img src="https://img.shields.io/badge/Cardinalidades-1%3A1_%7C_1%3AN_%7C_N%3AN-111827?style=for-the-badge&logo=diagramsdotnet&logoColor=f59e0b" alt="Cardinalidades" />
  <img src="https://img.shields.io/badge/Ferramenta-dbdiagram.io-111827?style=for-the-badge&logo=postgresql&logoColor=38bdf8" alt="Ferramenta" />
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
  <img src="https://github.com/user-attachments/assets/669c4870-a884-42cb-a8d4-f7723e46f00c" alt="Diagrama de Classes New Style" width="100%" />
  <br><br>
  <sub><b>Autoria Conjunta:</b> Modelagem elaborada e validada colaborativamente por todos os integrantes da equipe</sub>
  <br>
  <sub>Isaac Nascimento (<code>@isaacinr</code>) • Erick Sanchez (<code>@erick-sanchezz</code>) • Vitor Pizolato (<code>@VitorP2007</code>)</sub>
</div>


---

## 🗂️ Dicionário de Entidades

### 1. App `usuarios` (Autenticação & Perfil)
* **`User` (`auth_user`):** Entidade nativa de autenticação do Django (`username`, `email`, `password`, `is_staff`, `is_active`).
* **`Perfil` (`usuarios_perfil`):** Extensão do usuário contendo `telefone`, `saldo_xp`, `formato_rosto` (para consultoria de visagismo) e `foto`.

### 2. App `servicos` (Equipe & Catálogo)
* **`Barbeiro` (`servicos_barbeiro`):** Profissionais da barbearia (`nome`, `especialidade`, `bio`, `foto`, `ativo`).
* **`Servico` (`servicos_servico`):** Catálogo de cortes e procedimentos (`nome`, `descricao`, `preco`, `duracao_minutos`, `xp_recompensa`, `prompt_ia` e `imagem_exemplo`).

### 3. App `agendamentos` (Núcleo de Reservas)
* **`Agendamento` (`agendamentos_agendamento`):** Registro de horários marcados vinculando cliente, barbeiro e serviços (`data_hora`, `status`, `observacoes` e flag de controle `xp_creditado`).

### 4. App `fidelidade` (Gamificação & Prêmios)
* **`Recompensa` (`fidelidade_recompensa`):** Prêmios disponíveis para troca por pontos (`titulo`, `descricao`, `custo_xp`, `disponivel`, `imagem`).
* **`Resgate` (`fidelidade_resgate`):** Histórico de trocas realizadas pelos clientes (`data_resgate`, `codigo_voucher` único e status `utilizado`).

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
        <td><code>User</code></td>
        <td><code>Perfil</code></td>
        <td align="center"><img src="https://img.shields.io/badge/1_%3A_1-111827?style=flat-square&logoColor=f59e0b" alt="1:1" /></td>
        <td>Cada conta de login possui exatamente um perfil de cliente com saldo de XP e formato de rosto.</td>
      </tr>
      <tr>
        <td><code>Perfil</code></td>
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
        <td>Um agendamento pode combinar vários serviços (ex: Corte + Barba) e um serviço compõe vários agendamentos.</td>
      </tr>
      <tr>
        <td><code>Perfil</code></td>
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
    </tbody>
  </table>
</div>

---

