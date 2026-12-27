# Minha Sorte

Um caça-níquel de 3 rolos para quem gosta de testar a sorte por diversão. A
pessoa informa um apelido, joga e descobre como foi a sorte dela: quem forma um
trio na primeira etapa passa para a segunda. Depois o site explica, de forma
simples, qual era a chance daquele resultado.

- Sorteio honesto, feito no servidor, em que todos os símbolos têm a mesma
  chance.
- Projeto de hobby: sem apostas, dinheiro, prêmios, anúncios ou vendas.
- Custo zero: só serviços gratuitos.

> **Estado:** em desenvolvimento. O jogo já funciona no computador, com dados
> provisórios em memória; ainda não está publicado.

## Como jogar no seu computador (Windows, PowerShell)

Pré-requisito: Python 3.14. Na pasta do projeto:

```powershell
py -3.14 -m venv .venv                                            # só na primeira vez
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt # só na primeira vez
.\.venv\Scripts\python.exe ferramentas\servidor_local.py
```

Abra **http://127.0.0.1:8000** no navegador. Para parar, `Ctrl+C` no terminal.
Os dados ficam só na memória e somem ao parar o servidor. No
computador, o botão "Confirmar (modo local)" faz o papel do captcha.

## Como rodar os testes

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Para quem vai desenvolver

- Regras do jogo, arquitetura e pendências: [`CONTEXTO_CODIGO.md`](CONTEXTO_CODIGO.md)
- Visual, telas e decisões de layout: [`CONTEXTO_DESIGN.md`](CONTEXTO_DESIGN.md)
- Instruções para agentes de IA: [`AGENTS.md`](AGENTS.md) e [`CLAUDE.md`](CLAUDE.md)
