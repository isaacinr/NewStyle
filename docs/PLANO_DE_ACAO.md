<!-- Cabeçalho Animado (Typing SVG) -->
<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Playfair+Display&weight=700&size=36&duration=3000&pause=1000&color=F59E0B&center=true&vCenter=true&width=700&height=75&lines=Plano+de+A%C3%A7%C3%A3o+%E2%80%94+New+Style;%C3%89picos%2C+Sub-issues+%26+Etapas;Organiza%C3%A7%C3%A3o+do+Squad+LPW+I" alt="Plano de Ação Banner" />
</div>

<!-- Badges de Status -->
<div align="center">
  <img src="https://img.shields.io/badge/Metodologia-Kanban-111827?style=for-the-badge&logo=githubactions&logoColor=f59e0b" alt="Kanban" />
  <img src="https://img.shields.io/badge/M%C3%B3dulos_CRUD-5_Completos-111827?style=for-the-badge&logo=python&logoColor=10b981" alt="CRUDs" />
  <img src="https://img.shields.io/badge/V%C3%ADdeo_Demo-M%C3%A1x._10_min-111827?style=for-the-badge&logo=youtube&logoColor=ef4444" alt="Vídeo" />
</div>

<br>

<div align="center">
  <a href="./README.md">⬅ Voltar ao Dev Hub</a> •
  <a href="#-etapas-de-execução">Etapas</a> •
  <a href="#-épicos-e-sub-issues-kanban">Épicos do Squad</a>
</div>

---

## 🚀 Etapas de Execução

<div align="center">
  <table>
    <thead>
      <tr>
        <th align="center">🎯 Fase</th>
        <th align="left">📦 Entregáveis Obrigatórios</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td align="center"><img src="https://img.shields.io/badge/Fase_01-Modelagem-111827?style=flat-square&logoColor=f59e0b" alt="Fase 1" /></td>
        <td>Fechar <code>models.py</code> dos 4 apps, subir Diagrama de Classes em <code>/docs</code> (em equipe) e cadastrar todos os Épicos no Kanban.</td>
      </tr>
      <tr>
        <td align="center"><img src="https://img.shields.io/badge/Fase_02-Core_CRUD-111827?style=flat-square&logoColor=10b981" alt="Fase 2" /></td>
        <td>Implementar os <strong>5 CRUDs completos</strong> (FBVs + Forms + Templates Tailwind) e integrar branches na <code>main</code> via PR.</td>
      </tr>
      <tr>
        <td align="center"><img src="https://img.shields.io/badge/Fase_03-Features_IA-111827?style=flat-square&logoColor=38bdf8" alt="Fase 3" /></td>
        <td>Finalizar telas de Visagismo, Provador Virtual (IA), regras automáticas de XP e testes de permissão.</td>
      </tr>
      <tr>
        <td align="center"><img src="https://img.shields.io/badge/Fase_04-Entrega_Final-111827?style=flat-square&logoColor=a855f7" alt="Fase 4" /></td>
        <td>Gravar vídeo de apresentação (até 10 min) demonstrando o sistema e realizar o envio final da disciplina.</td>
      </tr>
    </tbody>
  </table>
</div>

---

## 🧩 Épicos e Sub-issues (Kanban)

> [!NOTE]
> Cada integrante deve criar seus **Épicos** na aba **Issues** e quebrar nas **Sub-issues** abaixo, vinculando ao GitHub Project.

### 👥 Equipe Geral — Modelagem Conjunta
<img src="https://img.shields.io/badge/Escopo-Arquitetura_de_Dados-111827?style=flat-square&logo=diagramsdotnet&logoColor=f59e0b" alt="Equipe" />

- **Épico 0: Diagrama de Classes & Banco de Dados**
  - [ ] Definir entidades, atributos e cardinalidades (`1:1`, `1:N` e `N:N`) em conjunto
  - [ ] Exportar o Diagrama de Classes completo e salvar em `/docs/diagrama-classes.png`

---

<table>
  <tr>
    <td width="68" align="center" valign="middle">
      <a href="https://github.com/isaacinr" target="_blank">
        <img src="https://github.com/isaacinr.png?size=54" width="54" height="54" alt="Isaac Nascimento" />
      </a>
    </td>
    <td valign="middle">
      <strong>Isaac Nascimento</strong> (<code>@isaacinr</code>)<br />
      <img src="https://img.shields.io/badge/Branch-feat%2Fusuarios--e--ia-111827?style=flat-square&logo=git&logoColor=f59e0b" alt="Branch Isaac" />
    </td>
  </tr>
</table>

- **Épico 1: Arquitetura Base & Autenticação**
  - [ ] Estruturar `base.html` com Tailwind CSS, navbar responsiva e `django.contrib.messages`
  - [ ] Configurar Login, Logout e proteção de rotas (`@login_required` / staff)
- **Épico 2: CRUD 1 — Usuários & Clientes (`usuarios`)**
  - [ ] Criar `models.py` de Perfil (telefone, saldo de XP, formato de rosto)
  - [ ] Implementar Forms e FBVs completas (Listar, Detalhar, Criar, Editar, Excluir)
  - [ ] Criar templates HTML do módulo de usuários
- **Épico 3: Experiência IA & Visagismo**
  - [ ] Criar tela interativa de Consultoria de Visagismo (formatos de rosto)
  - [ ] Criar Provador Virtual (IA) com upload de foto e prompts do catálogo
- **Épico 4: Integração & Entrega Final**
  - [ ] Revisar Pull Requests na `main` e validar todos os 5 CRUDs
  - [ ] Gravar vídeo de apresentação (até 10 minutos)

---

<table>
  <tr>
    <td width="68" align="center" valign="middle">
      <a href="https://github.com/erick-sanchezz" target="_blank">
        <img src="https://github.com/erick-sanchezz.png?size=54" width="54" height="54" alt="Erick Sanchez" />
      </a>
    </td>
    <td valign="middle">
      <strong>Erick Sanchez</strong> (<code>@erick-sanchezz</code>)<br />
      <img src="https://img.shields.io/badge/Branch-feat%2Fcatalogo--servicos-111827?style=flat-square&logo=git&logoColor=10b981" alt="Branch Erick" />
    </td>
  </tr>
</table>

- **Épico 1: Modelagem do App `servicos`**
  - [ ] Implementar `models.py` de `Barbeiro` e `Servico` e rodar migrações
- **Épico 2: CRUD 2 — Barbeiros (`servicos`)**
  - [ ] Implementar Forms e FBVs completas (Listar, Detalhar, Criar, Editar, Excluir)
  - [ ] Criar templates HTML da equipe de barbeiros
- **Épico 3: CRUD 3 — Serviços (`servicos`)**
  - [ ] Implementar Forms e FBVs completas (Listar, Detalhar, Criar, Editar, Excluir)
  - [ ] Estilizar vitrine pública de cortes, preços, XP e prompts de IA

---

<table>
  <tr>
    <td width="68" align="center" valign="middle">
      <a href="https://github.com/VitorP2007" target="_blank">
        <img src="https://github.com/VitorP2007.png?size=54" width="54" height="54" alt="Vitor Pizolato" />
      </a>
    </td>
    <td valign="middle">
      <strong>Vitor Pizolato</strong> (<code>@VitorP2007</code>)<br />
      <img src="https://img.shields.io/badge/Branch-feat%2Fagenda--e--xp-111827?style=flat-square&logo=git&logoColor=38bdf8" alt="Branch Vitor" />
    </td>
  </tr>
</table>

- **Épico 1: Modelagem de Agendamentos & Fidelidade**
  - [ ] Implementar `models.py` de `agendamentos` (`1:N` Cliente/Barbeiro e `N:N` Serviços)
  - [ ] Implementar `models.py` de `fidelidade` (`Recompensa` e `Resgate`)
- **Épico 2: CRUD 4 — Agendamentos (`agendamentos`)**
  - [ ] Implementar Forms e FBVs completas (Listar, Detalhar, Criar, Editar, Excluir)
  - [ ] Criar templates HTML do fluxo de agendamento
- **Épico 3: CRUD 5 — Recompensas & Motor XP (`fidelidade`)**
  - [ ] Implementar Forms e FBVs completas (Listar, Detalhar, Criar, Editar, Excluir)
  - [ ] Implementar soma automática de XP ao concluir corte e desconto de XP ao resgatar prêmio
