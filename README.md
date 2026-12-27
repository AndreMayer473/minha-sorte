# Minha Sorte

Um caça-níquel de 3 rolos para quem gosta de testar a sorte por diversão. A
pessoa informa um apelido, joga e descobre como foi a sorte dela: quem forma um
trio na primeira etapa passa para a segunda. Depois o site explica, de forma
simples, qual era a chance daquele resultado.

- Sorteio honesto, feito no servidor, em que todos os símbolos têm a mesma
  chance.
- Projeto de hobby: sem apostas, dinheiro, prêmios, anúncios ou vendas.
- Custo zero: só serviços gratuitos.

**Jogue em https://minha-sorte-seven.vercel.app**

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

## Como publicar de graça

O site usa os planos gratuitos de três serviços: **Vercel** (hospedagem),
**Upstash Redis** (contagens e histórico do dia) e **Cloudflare Turnstile**
(captcha). Os nomes dos menus foram conferidos em dezembro de 2026 e podem
mudar.

1. **Código:** tenha uma cópia deste repositório na sua conta do GitHub.
2. **Vercel:** crie um projeto a partir desse repositório. Não é preciso
   configurar comandos: a Vercel reconhece o FastAPI e a versão do Python. Anote
   o endereço que o site recebeu. O jogo só funciona depois dos passos
   seguintes.
3. **Banco de dados:** no [Marketplace da Vercel](https://vercel.com/marketplace/upstash),
   adicione o Upstash, crie um banco Redis no plano gratuito e ligue-o ao
   projeto. A integração cadastra sozinha as variáveis de acesso ao banco.
4. **Captcha:** no painel da Cloudflare, abra **Turnstile** > **Add widget**.
   Em *Hostname management*, informe o endereço do site (sem `https://`); em
   *Widget mode*, escolha **Managed**. Guarde as duas chaves: *sitekey*
   (pública) e *secret key* (secreta).
5. **Chaves do site:** gere dois textos aleatórios, rodando este comando duas
   vezes:

   ```powershell
   py -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

6. **Variáveis:** no projeto da Vercel, abra **Environment Variables** e
   cadastre, para o ambiente *Production*:

   | Nome | Valor |
   |---|---|
   | `CHAVE_COOKIE` | O primeiro texto aleatório |
   | `CHAVE_HMAC_IP` | O segundo texto aleatório |
   | `TURNSTILE_CHAVE_SITE` | A *sitekey* do Turnstile |
   | `TURNSTILE_CHAVE_SECRETA` | A *secret key* do Turnstile |

7. **Região (opcional):** em **Settings** > **Functions** > **Function
   Regions**, escolha a mais próxima do banco e dos jogadores. São Paulo é
   `gru1`.
8. **Publique de novo:** variáveis novas só valem no próximo deploy. Depois
   disso, cada envio para a branch `main` publica o site sozinho.
9. **Confira:** abra o site, jogue uma vez e veja se a jogada aparece no
   histórico. O captcha deve aparecer ao clicar em "Continuar" e, depois, na 21ª
   jogada do dia.

Nunca coloque as chaves secretas no código nem no GitHub. Se o site responder
"O jogo está indisponível no momento.", confira as variáveis e publique de novo.

## Para quem vai desenvolver

- Regras do jogo, arquitetura e pendências: [`CONTEXTO_CODIGO.md`](CONTEXTO_CODIGO.md)
- Visual, telas e decisões de layout: [`CONTEXTO_DESIGN.md`](CONTEXTO_DESIGN.md)
- Instruções para agentes de IA: [`AGENTS.md`](AGENTS.md) e [`CLAUDE.md`](CLAUDE.md)
