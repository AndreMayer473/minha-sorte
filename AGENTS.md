# Minha Sorte — instruções para agentes

Caça-níquel honesto de 3 rolos, sem apostas: a pessoa joga e o site explica a
chance do resultado dela. Python + FastAPI na Vercel, Upstash Redis, tela em
HTML/CSS/JS puro.

Este arquivo é lido pelo Codex e por outros agentes; o Claude Code o lê pelo
`CLAUDE.md`, que o importa.

## Forma de trabalho

- **Regras do jogo e do produto já foram decididas pelo usuário:** não altere,
  não remova e não acrescente funcionalidade sem perguntar. Ambiguidade ou
  conflito: pare e pergunte.
- **Trabalho em fases** (lista em `CONTEXTO_CODIGO.md`, seção 10). Ao fim de
  cada fase: rode os testes, resuma o que foi feito e espere a aprovação.
- **Explique as decisões técnicas de forma didática**: o usuário estuda
  Análise e Desenvolvimento de Sistemas. Escreva em português.
- **Não faça commit, push, deploy nem instale serviço externo sem avisar o
  usuário.**
- Consulte a documentação oficial atual da Vercel, do Upstash e do Turnstile
  antes de integrar; não presuma nomes de variáveis ou parâmetros.
- Ambiente: Windows, VS Code, PowerShell. Comandos de documentação precisam
  funcionar no PowerShell.

## Comandos

```powershell
py -3.14 -m venv .venv                                            # uma vez
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt # dependências
.\.venv\Scripts\python.exe -m pytest                              # testes
.\.venv\Scripts\python.exe ferramentas\servidor_local.py           # site em http://127.0.0.1:8000
```

## Arquivos de contexto

O conhecimento do projeto está dividido em dois arquivos. Juntos, eles são a
memória de trabalho do projeto: **o que vale hoje, por quê, onde está no código
e o que já foi medido**. Não são histórico nem changelog — o histórico é o git.

| Arquivo | O que guarda | Quando consultar |
|---|---|---|
| [`CONTEXTO_CODIGO.md`](CONTEXTO_CODIGO.md) | Programação: topologia, interfaces, comportamento de sistemas externos, regras de domínio, invariantes, armadilhas, pendências e ferramentas de desenvolvimento | Qualquer mudança de código, regra ou integração; antes de escrever um script de apoio |
| [`CONTEXTO_DESIGN.md`](CONTEXTO_DESIGN.md) | Design: princípios, paleta, tipografia, componentes, desenho de cada tela ou saída, armadilhas visuais e as **decisões vigentes do usuário** (seção 7) | Criar tela ou saída nova, ajustar layout, cor, texto de interface |

## Antes de começar

**Leia o arquivo de contexto da tarefa** (os dois, se ela mexe em tela ou
saída). Eles evitam refazer investigação que já foi feita e desfazer decisões
que o usuário já tomou.

- Não presuma o comportamento de APIs e serviços externos: a seção 6 do
  `CONTEXTO_CODIGO.md` lista o que foi testado ao vivo.
- Tela nova ou ajuste visual: siga os princípios (seção 1) e a receita
  (seção 4) do `CONTEXTO_DESIGN.md`, e confira nas decisões vigentes do
  usuário (seção 7) se o pedido não contradiz uma decisão anterior.
- Os arquivos são grandes: procure pelo título da seção ou por uma palavra e
  leia só o trecho; não os leia inteiros.

## Ao terminar qualquer mudança relevante

**Grave o que aprendeu no arquivo de contexto certo, editando a regra no
lugar** — não acrescente entrada de histórico. Mudou uma regra: reescreva o
trecho dela, e o texto que deixou de valer sai. Troque a data da linha
"Atualizado em" do topo.

- **`CONTEXTO_CODIGO.md`** — recurso novo, regra de negócio nova ou alterada,
  comportamento novo de API, decisão de arquitetura, invariante, arquivo
  criado ou removido, armadilha de código. Regras de manutenção na seção 12.
- **`CONTEXTO_DESIGN.md`** — desenho vigente de tela ou saída, cor, fonte,
  componente, ordem de seções, tema, armadilha visual. **Todo pedido de layout
  do usuário vira (ou substitui) um item das decisões vigentes (seção 7)**,
  com a data no fim. Regras de manutenção na seção 8.

Mudança que toca os dois atualiza os dois. Não duplique conteúdo: cada fato
mora em um arquivo, e o outro aponta para ele. Os números das seções e das
invariantes não mudam: o código os cita.

O `README.md` só muda quando muda **o que o projeto faz** ou **como se usa** —
detalhe técnico mora nos arquivos de contexto.

## Quando o Codex assume o trabalho

O Codex é usado quando os tokens do Claude acabam. Nesse caso ele trabalha
sozinho, no lugar do Claude:

- Segue tudo acima, inclusive gravar a memória nos arquivos de contexto ao
  terminar (não há documentador nessa situação).
- Não edita `.claude/`, nem a seção "Equipe de agentes" do `CLAUDE.md`, nem
  este arquivo: essas regras são do Claude principal.
- Termina cada sessão com um resumo para o Claude retomar: arquivos
  alterados, o que mudou em cada um, testes rodados com o resultado e o que
  ficou pendente.
