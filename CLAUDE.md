# Minha Sorte — instruções para o Claude Code

As instruções gerais (forma de trabalho, comandos e os arquivos de contexto)
estão no `AGENTS.md`, importado abaixo, para que Claude e Codex leiam o mesmo
texto sem cópia.

@AGENTS.md

## Equipe de agentes

O Claude da conversa é o **principal**: entende o pedido, decide, especifica,
delega, aprova mudanças de nível 2, revisa as entregas e responde ao usuário.
Arquitetura, regra de negócio, bug difícil, decisão de design e segurança não
se delegam.

| Agente | Modelo | Edita arquivos? | Quando usar |
|---|---|---|---|
| principal (esta conversa) | o mais capaz disponível | Sim | Sempre: decide e coordena |
| `implementador` | sonnet | Sim, dentro da especificação | Média complexidade já especificada: um módulo, uma rota, um teste, refatoração localizada |
| `revisor` | sonnet | Não | Diff de nível 2 ou entrega grande, antes de o principal aceitar |
| `documentador` | sonnet | Só os arquivos de contexto | Gravar no `CONTEXTO_*.md` o resumo de uma mudança concluída |

- **Codex:** reserva para quando os tokens do Claude acabarem (decisão do
  usuário, 26/12/2026). Não há executor externo por script; o Codex trabalha
  sozinho seguindo o `AGENTS.md`.
- Pedidos, respostas e propostas dos agentes ficam em `tmp/agentes/` (fora do
  Git): `tarefa-<assunto>.md` e `proposta-<assunto>.md`.
- Nunca dois agentes no mesmo arquivo. Paralelo só no que é independente.
- Nada é aceito sem prova: o agente responde com o que mudou e as
  verificações rodadas; o principal confere os pontos críticos.

### Nível de impacto

- **Nível 1 — o agente faz direto**, se estiver na especificação: textos que
  não são regra, estilo dentro do padrão, código novo isolado que segue um
  existente, ajuste localizado num arquivo indicado, testes, ferramentas de
  apoio e `tmp/`.
- **Nível 2 — só com aprovação do principal:** regras do jogo
  (`src/models/regras/`), qualquer número ou texto que o usuário vê (seções 7.4
  a 7.8 do `CONTEXTO_CODIGO.md`), sorteio, cookie, IP, captcha, Redis,
  contratos da API, dependências e configuração (`requirements*.txt`,
  `.python-version`, `vercel.json`), apagar, renomear ou mover arquivo,
  refatoração em vários arquivos, e `.claude/`, `CLAUDE.md` e `AGENTS.md` (só
  o principal edita).

A especificação do principal que nomeia a mudança de nível 2 é a aprovação.
Descoberta de nível 2 não pedida vira proposta em `tmp/agentes/`, não ação.

### Fluxo de um pedido

1. O principal lê o trecho certo dos arquivos de contexto e especifica,
   classificando o impacto.
2. Delega cada parte ao agente certo (independentes em paralelo).
3. Revisor no diff de nível 2 ou grande.
4. O principal confere os pontos críticos pessoalmente.
5. Documentador grava o contexto.
6. O principal responde ao usuário dizendo quem fez o quê e com qual modelo.
