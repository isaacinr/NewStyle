# Modelo de Dados — NewStyle

## Diagrama Entidade-Relacionamento (ERD)
![Diagrama Entidade-Relacionamento — NewStyle](docs/DER.png)



## Resumo dos Apps e Entidades

* **Usuários & Visagismo (`usuarios`)**
  * `usuarios_usuario`: entidade base de autenticação e controle de acesso (`django.contrib.auth`).
  * `usuarios_cliente`: extensão `1:1` com dados do cliente, saldo/nível de XP, formato de rosto e curvatura capilar.
  * `usuarios_referenciacorte`: catálogo de cortes de referência filtrados por formato de rosto e curvatura, vinculados opcionalmente a um serviço.
* **Serviços & Profissionais (`servicos`)**
  * `servicos_barbeiro`: perfil profissional vinculado `1:1` ao usuário.
  * `servicos_especialidade` e `servicos_barbeiroespecialidade`: relacionamento `N:N` entre barbeiros e suas especialidades.
  * `servicos_disponibilidadebarbeiro`: horários e dias da semana disponíveis por barbeiro (`1:N`).
  * `servicos_servico`: catálogo de serviços com preço, duração, XP gerado e prompt base para o provador IA.
* **Agendamentos (`agendamentos`)**
  * `agendamentos_agendamento`: reservas realizadas entre cliente e barbeiro (`1:N`), controlando status, valor total e crédito de XP.
  * `agendamentos_itemagendamento`: tabela associativa (`N:N` entre agendamento e serviço) registrando preço cobrado e duração de cada item.
* **Programa de Fidelidade (`fidelidade`)**
  * `fidelidade_recompensa`: catálogo de benefícios resgatáveis por XP.
  * `fidelidade_resgate`: histórico de resgates do cliente com geração de `codigo_voucher` único.
  * `fidelidade_movimentacaoxp`: extrato de créditos (vindos de agendamentos) e débitos (vindos de resgates) de XP do cliente.
