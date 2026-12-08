<!-- Cabeçalho Animado (Typing SVG) -->
<div align="center">
  <a href="https://github.com/isaacinr/NewStyle">
    <img src="https://readme-typing-svg.demolab.com?font=Playfair+Display&weight=700&size=42&duration=3000&pause=1000&color=F59E0B&center=true&vCenter=true&width=750&height=90&lines=New+Style+%E2%80%94+Barbearia+Digital;Gest%C3%A3o+Inteligente+%26+Visagismo;Provador+Virtual+com+IA+%26+XP" alt="New Style Banner" />
  </a>
</div>

<!-- Badges de Tecnologias -->
<div align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-111827?style=for-the-badge&logo=python&logoColor=f59e0b" alt="Python" />
  <img src="https://img.shields.io/badge/Django-6.1-111827?style=for-the-badge&logo=django&logoColor=10b981" alt="Django" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-111827?style=for-the-badge&logo=tailwind-css&logoColor=38bdf8" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/SQLite-111827?style=for-the-badge&logo=sqlite&logoColor=0ea5e9" alt="SQLite" />
</div>

<br>

<p align="center">
  Uma aplicação web completa que eleva o padrão de atendimento e gestão de barbearias.<br>
  Com um design sofisticado e autoral, o <strong>New Style</strong> integra recursos de <strong>Inteligência Artificial</strong>, <strong>Visagismo</strong> e <strong>Gamificação</strong> em uma experiência digital moderna.
</p>


---

## ✨ Funcionalidades Principais

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>📅 Agendamento Inteligente</h3>
      <p>Fluxo intuitivo para seleção de serviços, escolha de profissionais, datas e horários disponíveis, com histórico completo e gestão de atendimentos.</p>
    </td>
    <td width="50%" valign="top">
      <h3>🤖 Provador Virtual de Cortes (IA)</h3>
      <p>Ambiente interativo onde o cliente envia uma foto própria e utiliza prompts pré-configurados com referências do catálogo para pré-visualizar o corte.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📐 Consultoria de Visagismo</h3>
      <p>Guia visual interativo que auxilia o cliente a identificar o formato do seu rosto, recomendando os estilos de corte e barba mais harmônicos.</p>
    </td>
    <td width="50%" valign="top">
      <h3>🏆 Fidelidade Gamificada (XP)</h3>
      <p>A cada serviço concluído, o cliente acumula pontos de experiência (XP) que podem ser trocados por cupons de desconto, produtos ou cortes gratuitos.</p>
    </td>
  </tr>
</table>

---

## 🛠️ Arquitetura & Tecnologias

O sistema foi desenvolvido sob o padrão **MVT (Model-View-Template)** do Django, com foco em organização modular, integridade relacional e controle de acesso:

- **Back-end:** Python & Django
- **Banco de Dados:** Modelagem relacional via Django ORM com relacionamentos `1:N` e `N:N`
- **Autenticação & Segurança:** Gerenciamento de sessões, permissões e proteção de rotas via `django.contrib.auth`
- **Front-end:** HTML5, CSS3, JavaScript e Bootstrap CSS com interface responsiva e feedbacks dinâmicos
- **Documentação:** Diagrama de Classes completo disponível na pasta [`/docs`](./docs)

<br>

<div align="center">
  <table>
    <thead>
      <tr>
        <th align="left">📦 Módulo Funcional</th>
        <th align="center">⚙️ App Django</th>
        <th align="center">🔗 Cardinalidade</th>
        <th align="left">✨ Escopo & Regras de Negócio</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>01. Usuários & Clientes</strong></td>
        <td align="center"><img src="https://img.shields.io/badge/usuarios-111827?style=flat-square&logo=django&logoColor=f59e0b" alt="usuarios" /></td>
        <td align="center"><code>1:1</code> / <code>1:N</code></td>
        <td>CRUD + Detail View, autenticação (<code>auth</code>), saldo de XP e formato de rosto.</td>
      </tr>
      <tr>
        <td><strong>02. Barbeiros</strong></td>
        <td align="center"><img src="https://img.shields.io/badge/servicos-111827?style=flat-square&logo=django&logoColor=10b981" alt="servicos" /></td>
        <td align="center"><code>1:N</code></td>
        <td>CRUD + Detail View da equipe de profissionais, bio e especialidades.</td>
      </tr>
      <tr>
        <td><strong>03. Serviços</strong></td>
        <td align="center"><img src="https://img.shields.io/badge/servicos-111827?style=flat-square&logo=django&logoColor=10b981" alt="servicos" /></td>
        <td align="center"><code>N:N</code></td>
        <td>CRUD + Detail View do catálogo de cortes, preços, XP e prompts de IA.</td>
      </tr>
      <tr>
        <td><strong>04. Agendamentos</strong></td>
        <td align="center"><img src="https://img.shields.io/badge/agendamentos-111827?style=flat-square&logo=django&logoColor=38bdf8" alt="agendamentos" /></td>
        <td align="center"><code>1:N</code> + <code>N:N</code></td>
        <td>CRUD + Detail View conectando Cliente, Barbeiro e múltiplos Serviços.</td>
      </tr>
      <tr>
        <td><strong>05. Recompensas</strong></td>
        <td align="center"><img src="https://img.shields.io/badge/fidelidade-111827?style=flat-square&logo=django&logoColor=a855f7" alt="fidelidade" /></td>
        <td align="center"><code>1:N</code></td>
        <td>CRUD + Detail View do catálogo de prêmios e resgate via saldo de XP.</td>
      </tr>
    </tbody>
  </table>
</div>

---

## 📊 Diagrama de Classes

A modelagem relacional completa do banco de dados está armazenada na pasta [`/docs`](./docs) deste repositório.

<!-- Quando salvar a imagem do diagrama na pasta docs/, descomente a linha abaixo: -->
<!-- <p align="center"><img src="./docs/diagrama-classes.png" alt="Diagrama de Classes NewStyle" width="85%" /></p> -->

---

## 🚀 Como Executar Localmente

```bash
# 1. Clonar o repositório
git clone https://github.com/isaacinr/NewStyle.git
cd NewStyle

# 2. Criar e ativar o ambiente virtual
python -m venv venv

# No Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# No Linux/macOS:
source venv/bin/activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Aplicar as migrações do banco de dados
python manage.py migrate

# 5. Popular o banco com dados iniciais (barbeiros, serviços, recompensas e cortes)
python manage.py popular_banco

# 6. (Opcional) Executar a suíte de testes automatizados
python manage.py test

# 7. Iniciar o servidor de desenvolvimento
python manage.py runserver
```

---
### 🔑 Credenciais de Teste

Após executar `python manage.py popular_banco`, utilize os acessos abaixo para testar os diferentes níveis de permissão:

| Perfil de Acesso | Usuário (`username`) | Senha | Permissões |
| :--- | :--- | :--- | :--- |
| **Administrador (Staff)** | `admin` | `admin123` | Acesso total ao painel administrativo, CRUDs de gestão e conclusão de atendimentos. |
| **Cliente Comum (Carlos)** | `cliente1` | `cliente123` | Agendamento de horários, consultoria de visagismo, provador IA e resgate de XP (350 XP iniciais). |
| **Cliente Comum (Felipe)** | `cliente2` | `cliente123` | Agendamento de horários, consultoria de visagismo e acúmulo de XP (120 XP iniciais). |
| **Barbeiro** | `barbeiro_lucas` | `barbeiro123` | Visualização da agenda e acompanhamento de atendimentos. |

> **Nota sobre o Provador Virtual (IA):** Caso queira habilitar a análise multimodal via Gemini API, adicione `GEMINI_API_KEY=sua_chave` em um arquivo `.env` na raiz do projeto. Sem chave configurada, o sistema funciona normalmente em modo de simulação assistida.
---
<h3 align="center">👨‍💻 Criadores do Projeto</h3>

<table align="center">
  <tr>
    <td align="center" width="240px" valign="top">
      <a href="https://github.com/isaacinr" target="_blank">
        <img src="https://github.com/isaacinr.png?size=90" width="90px" height="90px" alt="Isaac Nascimento"/><br />
        <sub><b>Isaac Nascimento</b></sub>
      </a>
      <p align="center">
        <a href="https://github.com/isaacinr" target="_blank">
          <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Badge"/>
        </a>
      </p>
    </td>
    <td align="center" width="240px" valign="top">
      <a href="https://github.com/erick-sanchezz" target="_blank">
        <img src="https://github.com/erick-sanchezz.png?size=90" width="90px" height="90px" alt="Erick Sanchez"/><br />
        <sub><b>Erick Sanchez</b></sub>
      </a>
      <p align="center">
        <a href="https://github.com/erick-sanchezz" target="_blank">
          <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Badge"/>
        </a>
      </p>
    </td>
    <td align="center" width="240px" valign="top">
      <a href="https://github.com/VitorP2007" target="_blank">
        <img src="https://github.com/VitorP2007.png?size=90" width="90px" height="90px" alt="Vitor Pizolato"/><br />
        <sub><b>Vitor Pizolato</b></sub>
      </a>
      <p align="center">
        <a href="https://github.com/VitorP2007" target="_blank">
          <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Badge"/>
        </a>
      </p>
    </td>
  </tr>
</table>

<p align="center">
  <img src="https://www.gitskins.com/api/section/social?username=isaacinr&theme=github-dark&avatar=https%3A%2F%2Favatars.githubusercontent.com%2Fu%2F244819485%3Fu%3D3504f8ab141c3322f1535b7a92a8d7c224e01df0%26v%3D4" alt="isaacinr social visual" />
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/inrisaacnascimentoribeiro/" target="_blank">
    <img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn Badge"/>
  </a>
