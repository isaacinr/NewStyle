<!-- Cabeçalho Animado (Typing SVG) -->
<div align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Playfair+Display&weight=700&size=36&duration=3000&pause=1000&color=F59E0B&center=true&vCenter=true&width=700&height=75&lines=New+Style+%E2%80%94+Dev+Hub;Central+de+Documenta%C3%A7%C3%A3o+T%C3%A9cnica;Arquitetura%2C+Modelagem+%26+%C3%81gil" alt="Dev Hub Banner" />
</div>

<!-- Badges de Governança -->
<div align="center">
  <img src="https://img.shields.io/badge/Metodologia-Scrum_%2B_XP_(Kanban)-111827?style=for-the-badge&logo=github&logoColor=f59e0b" alt="Scrum + XP" />
  <img src="https://img.shields.io/badge/Padr%C3%A3o-Django_MVT_(FBV)-111827?style=for-the-badge&logo=django&logoColor=10b981" alt="Django FBV" />
  <img src="https://img.shields.io/badge/Entrega_Final-08%2F12%2F2026-111827?style=for-the-badge&logo=clockify&logoColor=38bdf8" alt="Prazo" />
</div>

<br>

<p align="center">
  Área técnica interna da equipe de desenvolvimento do <strong>New Style</strong>.<br>
  Aqui ficam centralizados o plano de ação, práticas ágeis (Scrum + XP) e a modelagem do sistema.
</p>

<div align="center">
  <a href="../README.md">⬅ Voltar ao Início</a> •
  <a href="#-documentos--artefatos">Artefatos</a> •
  <a href="#-regras-de-colaboração-git--xp">Git & XP</a> •
  <a href="#-squad-de-desenvolvimento">Squad</a>
</div>

---

## 📑 Documentos & Artefatos

<div align="center">
  <table>
    <thead>
      <tr>
        <th align="left">📄 Documento / Arquivo</th>
        <th align="center">🏷️ Categoria</th>
        <th align="left">📝 Descrição & Finalidade</th>
        <th align="center">👤 Responsável</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong><a href="./PLANO_DE_ACAO.md">📋 Plano de Ação & Kanban</a></strong></td>
        <td align="center"><img src="https://img.shields.io/badge/Gest%C3%A3o-111827?style=flat-square&logo=trello&logoColor=f59e0b" alt="Gestão" /></td>
        <td>Épicos, Sub-issues, cronograma de sprints e divisão das branches da equipe.</td>
        <td align="center"><code>Equipe Geral</code></td>
      </tr>
      <tr>
        <td><strong><a href="./DIAGRAMA_CLASSES.md">📊 Diagrama de Classes</a></strong></td>
        <td align="center"><img src="https://img.shields.io/badge/Modelagem-111827?style=flat-square&logo=diagramsdotnet&logoColor=10b981" alt="Modelagem" /></td>
        <td>Estrutura completa das entidades, atributos e cardinalidades (<code>1:1</code>, <code>1:N</code>, <code>N:N</code>).</td>
        <td align="center"><code>Equipe Geral</code></td>
      </tr>
      <tr>
        <td><strong><a href="./DER.png">🗄️ Diagrama Entidade-Relacionamento (DER)</a></strong></td>
        <td align="center"><img src="https://img.shields.io/badge/Banco_de_Dados-111827?style=flat-square&logo=sqlite&logoColor=38bdf8" alt="DER" /></td>
        <td>Modelagem relacional lógica/física das tabelas, chaves primárias e estrangeiras.</td>
        <td align="center"><code>Equipe Geral</code></td>
      </tr>
    </tbody>
  </table>
</div>

---

## 🚦 Regras de Colaboração Git & XP

> [!IMPORTANT]
> **Proteção da Branch Principal (`main`):** Nenhum integrante deve realizar *push* direto na `main`. Todas as entregas passam obrigatoriamente por **branch dedicada + Pull Request + validação nos testes**.

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>🌿 1. Sprints & Branches por Escopo</h4>
      <p>Organização iterativa (Scrum + Kanban) com desenvolvimento isolado em branches temáticas (<code>feat/usuarios-e-ia</code>, <code>feat/catalogo-servicos</code>, <code>feat/agenda-e-xp</code>).</p>
    </td>
    <td width="50%" valign="top">
      <h4>👥 2. Práticas XP (Pair Programming & Testes)</h4>
      <p>Sessões de <strong>programação em dupla</strong> para resolução de bugs, revisão cruzada de PRs e suíte de testes automatizados (<code>python manage.py test</code>).</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h4>🔗 3. Vínculo com Kanban</h4>
      <p>Na descrição de todo Pull Request, inclua <code>Closes #numero-da-issue</code> para mover o card automaticamente para <strong>Concluído</strong>.</p>
    </td>
    <td width="50%" valign="top">
      <h4>⚙️ 4. Padrão CRUD (FBV)</h4>
      <p>Todos os 5 módulos devem implementar <strong>Listar, Detalhar, Criar, Editar e Excluir</strong> usando exclusivamente <em>Function-Based Views</em>.</p>
    </td>
  </tr>
</table>

---

## 👨‍💻 Squad de Desenvolvimento

<div align="center">
  <table>
    <thead>
      <tr>
        <th align="center">Integrante</th>
        <th align="center">Branch Principal</th>
        <th align="left">Módulos & Responsabilidades</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Isaac Nascimento</strong><br><sub><code>@isaacinr</code></sub></td>
        <td align="center"><code>feat/usuarios-e-ia</code></td>
        <td>Arquitetura Base, Auth, <strong>CRUD Usuários</strong>, Visagismo e Provador Virtual (IA).</td>
      </tr>
      <tr>
        <td><strong>Erick Sanchez</strong><br><sub><code>@erick-sanchezz</code></sub></td>
        <td align="center"><code>feat/catalogo-servicos</code></td>
        <td><strong>CRUD Barbeiros</strong>, <strong>CRUD Serviços</strong> e Vitrine Pública.</td>
      </tr>
      <tr>
        <td><strong>Vitor Pizolato</strong><br><sub><code>@VitorP2007</code></sub></td>
        <td align="center"><code>feat/agenda-e-xp</code></td>
        <td><strong>CRUD Agendamentos</strong> (<code>1:N</code> / <code>N:N</code>), <strong>CRUD Recompensas</strong> e Motor de XP.</td>
      </tr>
    </tbody>
  </table>
</div>
