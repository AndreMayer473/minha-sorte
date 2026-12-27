# Minha Sorte — contexto do código

**Atualizado em:** 27/12/2026

> **O que é este arquivo.** A memória de trabalho da programação do projeto,
> para uma IA (ou pessoa nova) continuar o desenvolvimento sem repetir
> investigação: **o que vale hoje, por quê, onde está no código e o que já foi
> medido**. **Não é histórico:** o histórico é o git
> (`git log -p -- CONTEXTO_CODIGO.md`).
>
> **Como usar.** Procure pelo título da seção ou por uma palavra e leia só o
> trecho; não leia o arquivo inteiro.
>
> **Aparência** (telas, cores, efeitos, decisões de layout do usuário) mora
> em [`CONTEXTO_DESIGN.md`](CONTEXTO_DESIGN.md).
>
> **Mantenha-o atualizado editando no lugar** — regras na seção 12.

| Seção | Assunto |
|---|---|
| 1 | O que é |
| 2 | Estado atual e números medidos |
| 3 | Como rodar e como verificar |
| 4 | Topologia dos arquivos |
| 5 | Interfaces do projeto |
| 6 | Comportamento de sistemas externos |
| 7 | Regras de domínio (7.1 termos · 7.2 símbolos · 7.3 categorias · 7.4 probabilidades · 7.5 textos do resultado · 7.6 detalhe por etapa · 7.7 histórico · 7.8 limites · 7.9 apelido · 7.10 dia e meia-noite · 7.11 fora do escopo · 7.12 versões) |
| 8 | Decisões de arquitetura e invariantes |
| 9 | Armadilhas já descobertas |
| 10 | Pendências e limitações |
| 11 | Ferramentas de desenvolvimento |
| 12 | Como manter este arquivo |

---

## 1. O que é

Site com um caça-níquel de 3 rolos: a pessoa informa um apelido, joga e
descobre como foi a sorte dela naquela tentativa; depois o site explica, de
forma simples, qual era a chance daquele resultado.

- **Público:** pessoas que acreditam em sorte e querem testar por diversão.
- **Diferencial:** sorteio honesto e probabilidade explicada com a jogada da
  própria pessoa.
- **Hobby, sem fins lucrativos:** sem apostas, dinheiro, prêmios, anúncios ou
  vendas.
- **Custo zero:** só serviços e bibliotecas gratuitos, sem cartão cadastrado.

O que entrega:

1. Tentativa sorteada no servidor: uma jogada na primeira etapa e, só com trio
   nela, uma na segunda (7.1 a 7.4).
2. Tela de resultado com a categoria e a chance dela (7.5).
3. Detalhe da chance em cada etapa (7.6).
4. Histórico público das últimas 20 tentativas do dia (7.7).
5. Limites de tentativas, captcha e bloqueio por IP (7.8).
6. Perguntas frequentes, com texto fixo em `public/index.html` (desenho:
   `CONTEXTO_DESIGN.md`, 4.7). Mudou uma regra: confira esse texto.
7. Rodapé com a versão e página de versões, com texto fixo em
   `public/versoes.html` (7.12; desenho: `CONTEXTO_DESIGN.md`, 4.8).

Sistemas externos: **Vercel** (hospedagem, plano Hobby), **Upstash Redis**
(dados, plano gratuito), **Cloudflare Turnstile** (captcha, plano gratuito).

Repositório git local, branch `main` = produção (seção 8, invariante 22).
Fora do versionamento: `.env`, `.venv/`, `tmp/`, `.vercel/` e a pasta
`docs/`, que fica só no PC (pedido do usuário, 27/12/2026; ver `.gitignore`).
Os outros `.md` vão para o GitHub.

A especificação original do usuário está em
`docs/prompt-minha-sorte.md` (só no PC), para consulta:
a regra vigente é a deste arquivo e do de design.

## 2. Estado atual e números medidos

- **Fase 1 (base) concluída:** estrutura MVC, arquivos de contexto,
  `CLAUDE.md`, `AGENTS.md`, `README.md`, equipe de agentes e teste de fumaça.
- **Fase 2 (regras do jogo) concluída:** sorteio, classificação,
  probabilidades e textos, com testes.
- **Fases 3 (API e dados), 4 (tela), 5 (segurança) e 6 (publicação)
  concluídas** em 27/12/2026.
- **No ar** em https://minha-sorte-seven.vercel.app (o endereço
  `minha-sorte.vercel.app` é de terceiros). Repositório público:
  https://github.com/AndreMayer473/minha-sorte. Função e Upstash em São Paulo
  (`gru1`), planos gratuitos.
- **Captcha (Turnstile) no ar,** com a regra da entrada e a cada 20 jogadas
  (7.8), e **som no ar**, publicados em 27/12/2026. Conferido ao vivo: a entrada
  pede o captcha. Falta confirmar o widget até o fim e ouvir o som num celular.
  A contagem do captcha no jogo só pelo navegador foi publicada no mesmo dia.
- Testado ao vivo em 27/12/2026, só com pedidos recusados: campo extra e texto
  malformado (422), cookie e token de captcha inventados, palavrão, histórico
  com parâmetro ou `Authorization` (400), `/docs` (404) e cabeçalhos do
  `vercel.json`.
- **Filtro de palavrões no ar (7.9)**; versão reforçada publicada em 27/12/2026.
- Testado ao vivo em 27/12/2026: chaves da Vercel aceitas e token falso
  recusado (403).
- Testado ao vivo em 27/12/2026, com 3 jogadas: `public/index.html` em `/`,
  imports `src.…`, variáveis `KV_REST_API_*`, script Lua, `MULTI`, contagem por
  navegador, só a 1ª jogada no histórico e cookie HttpOnly/Secure. Jogada em
  0,1 a 0,3 s.
- Medido em 27/12/2026: 640 testes passando em cerca de 6 s.
- **Versão no ar: 1.2 (7.12),** publicada em 27/12/2026.
- Medido em 27/12/2026 no Chrome headless, com o captcha local e com as chaves
  de teste do Turnstile (360 e 320 px): entrada, 21ª jogada, widget que falha e
  token recusado, sem repetição. Com as chaves de teste, também o desafio
  interativo.
- Medido em 27/12/2026: o script Lua decide igual a `limites.avaliar` em 67.600
  combinações.
- Medido em 26/12/2026 no Chrome headless: tela percorrida em 360, 320 e
  1200 px de largura, sem rolagem horizontal.
- Medido em 26/12/2026 no servidor local, com curl: páginas 200, tentativa
  aceita, campo extra 422, histórico com `Cache-Control`, cookie HttpOnly e
  Secure.
- Testes de mutação manuais fizeram a suíte falhar com cada erro proposital:
  percentual, classificação, rolos dependentes, sorteio repetido quando sai
  "sem sorte" e import de rede em `regras/`.

## 3. Como rodar e como verificar

Comandos no PowerShell, na raiz do projeto. Eles chamam o Python do `.venv`
pelo caminho, sem precisar ativar o ambiente (evita o erro de
`ExecutionPolicy` do Windows ao rodar `Activate.ps1`).

| Para quê | Comando |
|---|---|
| Criar o ambiente (uma vez) | `py -3.14 -m venv .venv` |
| Instalar dependências | `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt` |
| Rodar os testes | `.\.venv\Scripts\python.exe -m pytest` |
| Rodar o site no PC (http://127.0.0.1:8000) | `.\.venv\Scripts\python.exe ferramentas\servidor_local.py` |

O servidor local usa dados em memória, captcha local e chaves de
desenvolvimento, e monta `public/` (só ali; ver seção 11).

| Variável de ambiente | Para que serve |
|---|---|
| `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN` | Acesso ao Redis |
| `KV_REST_API_URL` / `KV_REST_API_TOKEN` | O mesmo, com os nomes da integração da Vercel |
| `CHAVE_COOKIE` | Assina o cookie do navegador |
| `CHAVE_HMAC_IP` | Gera o HMAC do IP |
| `MINHA_SORTE_DADOS=memoria` | Só no PC: dados em memória, sem Redis |
| `MINHA_SORTE_CAPTCHA=local` | Só no PC: captcha local |
| `TURNSTILE_CHAVE_SITE` | Chave do widget do Turnstile; pública, vai para a tela |
| `TURNSTILE_CHAVE_SECRETA` | Valida o token no Turnstile; só no servidor |

Para ver o widget no PC, defina `$env:MINHA_SORTE_CAPTCHA = "turnstile"` antes
de rodar o `servidor_local.py`, que já traz as chaves de teste públicas da
Cloudflare.

Modelo sem valores: `.env.example`. Leitura: `src/config.py`.

**Nada lê o arquivo `.env`.** Na Vercel, as variáveis são cadastradas no painel
do projeto; no PC, definidas no PowerShell. O `servidor_local.py` usa memória
por padrão.

- `requirements.txt`: só produção (a Vercel instala este). `requirements-dev.txt`
  inclui o de produção e acrescenta as ferramentas de teste.
- `pytest.ini` põe a raiz no caminho de importação: os testes importam
  `src.main`, `src.models...`.
- Os testes não precisam de rede, Redis nem credencial. Os das regras do
  jogo não podem passar a precisar (invariante 15).
- `tests/conftest.py` troca as dependências (`app.dependency_overrides`):
  repositório em memória, captcha local, relógio controlável. O cliente usa
  `base_url` https, porque o cookie é Secure. Os clientes `cliente` e
  `novo_cliente` já passaram pela entrada (7.8); `cliente_na_porta` acabou de
  abrir o site; `entrar` faz o "Continuar" com captcha.

| Arquivo de teste | O que cobre |
|---|---|
| `tests/test_estrutura.py` | O app carrega; `public/` não é montada (invariante 18); `/docs`, `/redoc` e `/openapi.json` desligadas |
| `tests/test_upstash.py` | Banco travado (servidor falso no PC) vira `ErroDeDados`; tempo limite vale por padrão |
| `tests/test_regras.py` | Testes obrigatórios 1, 2 e 3: todas as tentativas possíveis e contagens; percentuais e aproximações exibidos batem com as frações; sorteio só com símbolos da etapa, uma chamada de `secrets.choice` por rolo; tentativa impossível recusada. Também a invariante 15 (imports analisados com `ast`) |
| `tests/test_textos.py` | Teste obrigatório 4: textos literais de resultado, detalhe, histórico, plurais e avisos; regras gerais dos textos em todas as tentativas possíveis |
| `tests/test_api.py` | Testes obrigatórios 5 a 9 (campo extra, limites e captcha, simultaneidade, meia-noite, apelido), cookie, histórico, falha do Redis e sorteio só depois dos limites |
| `tests/test_captcha.py` | Validação do Turnstile sem rede, escolha do validador e fluxo do captcha na API |
| `tests/test_limites.py` | Limites do histórico, do captcha e do IP |
| `tests/test_dia.py` | Dia e meia-noite de São Paulo |
| `tests/test_apelido.py` | Formato do apelido |
| `tests/test_identificacao.py` | Cookie assinado, prova do captcha e HMAC do IP |
| `tests/test_filtro_apelido.py` | Filtro de palavrões: nomes que passam, palavrões e disfarces recusados, e toda palavra da lista é recusada |
| `tests/test_tela.py` | Aviso de privacidade no HTML com o texto literal, antes do jogo; mensagem de apelido inválido igual à do servidor, contador abaixo do botão "Jogar" e linha da etapa abaixo dele, contador escondido no início, aviso do histórico só na primeira do dia sem trio, FAQ depois do histórico com números e categorias iguais aos do servidor e sem revelar o limite de tentativas, mapa de plurais do histórico = `PLURAIS`, máquina escondida até a identificação, captcha da entrada antes da máquina, um SVG por símbolo, botão de som ligado no início, som que não dá pista do resultado, músicas escolhidas pelo usuário, rodapé com a versão mais nova nas duas páginas, versões em ordem, página de versões sem citar captcha nem limite, JS sem `innerHTML`, cor hex só no `:root` do CSS |

## 4. Topologia dos arquivos

O servidor segue **MVC** (pedido do usuário, 26/12/2026):

- **Model** (`src/models/`): as regras do jogo e o acesso aos dados.
- **View** (`src/views/` no servidor e `public/` no navegador): como a
  informação é apresentada — os textos e o formato da resposta; as páginas.
- **Controller** (`src/controllers/`): recebe a requisição HTTP, chama os
  models, entrega o resultado à view e responde.

| Caminho | Papel | Estado |
|---|---|---|
| `src/main.py` | Cria o `app` do FastAPI (a Vercel o encontra aqui), registra os controllers e responde 503 para `ErroDeDados`, `ErroDeConfiguracao` e `ErroDeCaptcha` | existe |
| `vercel.json` | Cabeçalhos de segurança do site (seção 6) | existe |
| `src/config.py` | `Config`, `ErroDeConfiguracao`, `carregar()`: variáveis de ambiente (seção 3) | existe |
| `src/controllers/dependencias.py` | `obter_config`, `obter_repositorio`, `obter_captcha`, `obter_agora`: injeção de dependência do FastAPI | existe |
| `src/controllers/tentativas.py` | `POST /api/tentativas`, `PedidoTentativa`, leitura do IP | existe |
| `src/controllers/apelido.py` | `POST /api/apelido` (a entrada: apelido e captcha), `PedidoApelido` e `conferir(texto)`, usada também em `tentativas.py` | existe |
| `src/controllers/navegador.py` | Cookies `ms_navegador` e `ms_captcha` e as respostas que os levam: `identificar`, `confirmou_captcha_hoje`, `responder`, `recusar_cookie`, `pedir_captcha`; usado por `apelido.py` e `tentativas.py` | existe |
| `src/controllers/historico.py` | `GET /api/historico` e o cache de 10 s | existe |
| `src/models/regras/` | Regras puras, sem rede (abaixo) | existe |
| `src/models/regras/limites.py` | Constantes dos limites, `Situacao`, `avaliar`, `exige_captcha`, `aparece_no_historico` | existe |
| `src/models/regras/dia.py` | `agora()`, `dia_de`, `proxima_meia_noite` (America/Sao_Paulo) | existe |
| `src/models/regras/apelido.py` | `normalizar`, `validar` (só o formato) | existe |
| `src/models/regras/filtro_apelido.py` | `e_ofensivo(apelido)`: filtro de palavrões (7.9) | existe |
| `src/models/regras/palavras_bloqueadas.py` | A lista do filtro: `TRECHOS`, `PALAVRAS`, `SOZINHAS`, `SO_COM_NUMERO` | existe |
| `src/models/regras/identificacao.py` | Cookie assinado com HMAC (`assinar`, `verificar`), prova do captcha (`provar_captcha`, `captcha_provado`) e `hash_do_ip` (IP com a data) | existe |
| `src/models/regras/simbolos.py` | Identificadores dos símbolos, `SIMBOLOS_POR_ETAPA`, `NOMES` (rótulo na máquina, com acento e maiúscula), `PLURAIS`, tipo `Jogada`, `trio(jogada)` e dataclass `Tentativa` (imutável; `etapa2` é None sem trio na primeira; recusa símbolo fora da etapa, número errado de rolos e segunda etapa sem trio na primeira) | existe |
| `src/models/regras/sorteio.py` | `sortear_jogada(etapa)`, `sortear_tentativa()` | existe |
| `src/models/regras/classificacao.py` | `Categoria`, `Resultado`, `classificar(tentativa)` | existe |
| `src/models/regras/probabilidades.py` | `CHANCE_DO_RESULTADO` (a chance mostrada com cada resultado), `CHANCE_TRIO_NA_PRIMEIRA`, `CHANCE_TRIO_NA_SEGUNDA`, `CHANCE_MESMO_TRIO_NA_SEGUNDA` e `CHANCE_OUTRO_TRIO_NA_SEGUNDA` | existe |
| `src/models/dados/repositorio.py` | Contrato: `Protocol Repositorio`, `Reserva`, `ErroDeDados`, chaves `ms:<data>:navegador:<código>`, `ms:<data>:ip:<hmac>`, `ms:<data>:historico` | existe |
| `src/models/dados/memoria.py` | `RepositorioEmMemoria` (testes e PC) | existe |
| `src/models/dados/upstash.py` | `RepositorioUpstash`: script Lua de reserva, `MULTI` no histórico e tempo limite de 5 s (`TEMPO_LIMITE_S`) | existe |
| `src/models/externos/captcha.py` | `CaptchaTurnstile`, `CaptchaLocal` (aceita o token `"local"`), `CaptchaIndisponivel` (falta alguma das chaves: recusa tudo) e `ErroDeCaptcha` | existe |
| `src/views/textos.py` | `linhas_resultado`, `linhas_passagem`, `linhas_detalhe`, `frase_historico`, `AVISO_LIMITE`, `MENSAGENS_DE_ERRO` | existe |
| `src/views/respostas.py` | Monta o JSON: `resposta_tentativa`, `resposta_historico`, `resposta_erro`, `item_para_guardar`, `item_do_historico` | existe |
| `public/index.html`, `public/versoes.html`, `public/css/estilo.css` | Página do jogo, página de versões (sem JS; 7.12) e o estilo das duas; a Vercel serve `public/` direto | existe |
| `public/js/` | `app.js` (lógica da tela), `animacao.js` (só animação: rolos, `puxarAlavanca` e confetes), `som.js` (toca a música do giro, a parada e a comemoração, com Web Audio; guarda a escolha em `ms_som`), `musicas.js` (as notas de cada música, só dados; `GIRO` e `VITORIA` escolhem qual toca), `api.js` (chamadas), `historico.js` (lista do dia), `identificacao.js` (confere o apelido, 7.9), `contador.js` (jogadas fora do histórico: `registrar` guarda, `atualizar` mostra, `esconder`; `app.js` decide quando mostrar, 7.8), `captcha.js` (carrega o script da Cloudflare só quando o servidor pede, o que acontece já na entrada; mostra e remove o widget), `imagens.js` (cria as imagens e medalhas; usado por `app.js`, `animacao.js` e `historico.js`) | existe |
| `public/img/` | `simbolos/*.svg` (5), `maquina.svg` (gabinete), `estrela.svg`, `sem-trio.svg`, `som-ligado.svg`, `som-desligado.svg` e `coracao.svg` (rodapé) | existe |
| `ferramentas/servidor_local.py` | Site inteiro no PC (seção 11) | existe |
| `tests/` | pytest e `conftest.py` (cobertura na seção 3) | existe |
| `docs/` | Só no PC, fora do Git. Especificação original e guias de método (`AJUSTE_DE_PROJETO.md`, `REFERENCIA_AGENTES_E_SKILLS.md`) | existe |
| `.claude/agents/` | Equipe de agentes do Claude Code (ver `CLAUDE.md`) | existe |
| `requirements.txt` / `requirements-dev.txt` | Dependências fixadas de produção / de desenvolvimento | existe |
| `.python-version` | Python 3.14, lido pela Vercel e igual ao local | existe |
| `pytest.ini` | Configuração do pytest | existe |
| `.gitattributes` | Finais de linha LF em qualquer sistema | existe |
| `.env.example` | Nomes das variáveis de ambiente, sem valores | existe |

**Quem importa de quem** (setas = "pode importar"):

- `main` → `controllers`; e, para tratar erros, `views`, `ErroDeDados`,
  `ErroDeConfiguracao` e `ErroDeCaptcha`
- `controllers` → `models`, `views`, `config`
- `src/config.py` é lido só pelos controllers (`main` importa dele apenas a
  exceção); os models recebem valores por parâmetro
- `views` → `models/regras` (nomes e plurais dos símbolos)
- `models/dados` e `models/externos` → `models/regras`
- `models/regras` → só a biblioteca padrão do Python. Nunca importa FastAPI,
  Redis, rede ou `views` (invariante 15).
- Ninguém importa `controllers`, exceto `main`.

**Forma do import:** dentro de `models/regras/` é relativo
(`from .simbolos import ...`); `views` usa o absoluto (`src.models.regras...`).

Skills: nenhuma (o projeto não faz chamada de IA).

## 5. Interfaces do projeto

**POST /api/tentativas**

- Entrada: `{"apelido": str, "token_captcha": str|null}`. Campo extra → 422
  (invariante 24).
- Ordem: valida o apelido (formato e palavrões) → identifica navegador e IP → valida o captcha, se
  veio → reserva a tentativa (limites, atômico) → sorteia (7.1) → registra no histórico → responde (invariante 19).
- Saída 200:

| Campo | Conteúdo |
|---|---|
| `numero_tentativa` | Número da tentativa no dia, no navegador |
| `etapa1`, `etapa2` | Lista de `{"id", "nome"}`; `etapa2` é null sem trio na primeira |
| `simbolos_da_etapa1`, `simbolos_da_etapa2` | Lista de `{"id", "nome"}` com todos os símbolos da etapa (para o giro) |
| `resultado` | `id` do `Resultado` (7.3) |
| `categoria` | Nome da categoria |
| `textos` | `{"resultado": [3 linhas], "detalhe": [2], "aviso_limite": [2], "passagem": [2] ou null (sem trio na primeira)}` |
| `item_historico` | Item como no GET, ou null se a tentativa não vai para o histórico (só a primeira do dia vai) |

- Sem cookie no pedido: `Set-Cookie ms_navegador` (HttpOnly, Secure,
  SameSite=Lax, 1 ano).
- Token aprovado: cria também o `ms_captcha` (invariante 11).
- Erros: `{"erro", "mensagem"}` (o 422 também: o
  padrão do FastAPI repetia a entrada e dava erro 500 com texto malformado). O
  POST responde com `Cache-Control: no-store`. Textos em `MENSAGENS_DE_ERRO`
  (`src/views/textos.py`):

| Status | `erro` | `mensagem` |
|---|---|---|
| 400 | `apelido_invalido` | `Use de 2 a 20 caracteres: letras, números, espaço, ponto, hífen ou sublinhado.` |
| 400 | `apelido_bloqueado` | `Este apelido não é permitido. Escolha outro.` |
| 400 | `cookie_invalido` (apaga o cookie) | `Não foi possível reconhecer este navegador. Recarregue a página.` |
| 422 (POST) e 400 (histórico com parâmetro) | `pedido_invalido` | `Pedido inválido.` |
| 403 | `captcha_necessario` (+ `modo_captcha`: `"local"`, `"turnstile"` ou null; + `chave_site_captcha`: só no modo `"turnstile"`, senão null) | `Confirme que você não é um robô para continuar.` |
| 429 | `limite_diario` | `O limite de tentativas de hoje foi atingido. O jogo libera de novo à meia-noite (horário de Brasília).` |
| 503 | `indisponivel` | `O jogo está indisponível no momento.` |

- O 503 `indisponivel` cobre também a falha na consulta à Cloudflare: não
  sorteia nem conta.
- A mensagem de `indisponivel` não afirma que nada foi registrado: se a
  gravação no histórico falha depois do sorteio, a resposta é esse 503, com o
  cookie novo e sem o resultado, e a tentativa fica contada (invariante 14).

**POST /api/apelido**

- Entrada: `{"apelido": str, "token_captcha": str|null}`. Campo extra → 422. A
  tela chama ao clicar em "Continuar".
- Ordem: valida o apelido → identifica o navegador (cookie) → exige o captcha,
  se ele ainda não confirmou hoje (7.8).
- Saída 200 `{"apelido": <normalizado>}`, com `Set-Cookie` `ms_navegador` (se
  faltar) e `ms_captcha` (quando o captcha é confirmado nesse pedido).
- Erros, no formato acima: 400 `apelido_invalido` ou `apelido_bloqueado`; 403
  `captcha_necessario`, igual ao da outra rota e sem criar cookie; 400
  `cookie_invalido`; 503.
- Não conta tentativa nem usa o Redis.
- `POST /api/tentativas` confere o apelido de novo com a mesma função
  (`conferir`): esta rota dá para pular pelo F12.

**GET /api/historico**

- Saída: `{"agora": epoch, "itens": [{"frase", "resultado", "momento"}]}`,
  as últimas 20 do dia (7.7). Sem IP, código do navegador nem identificador
  (invariante 20).
- `Cache-Control: public, max-age=0, s-maxage=10`: a CDN segura 10 s, para
  caber no plano gratuito do Redis; o navegador não guarda.
- Endereço com parâmetro (`?x=1`) ou cabeçalho `Authorization` → 400 sem ler o
  Redis: a CDN guarda uma cópia por endereço completo (medido em 27/12/2026) e
  não usa o cache com `Authorization`; cada pedido seria uma leitura.

## 6. Comportamento de sistemas externos

**Vercel** — lido na documentação oficial em 26/12/2026 (testado ao vivo:
seção 2):

- Detecta o FastAPI por uma variável `app` em `app.py`, `index.py`,
  `server.py`, `main.py`, `wsgi.py` ou `asgi.py`, na raiz ou em `src/` ou
  `app/`. `src/main.py` está na lista.
- Serve `public/` pela CDN na raiz do site (`public/logo.svg` → `/logo.svg`).
  A documentação diz para **não** montar `public/` com `app.mount()`.
- Python suportado: 3.12 (padrão), 3.13, 3.14 e 3.15. A versão vem de
  `.python-version`, `pyproject.toml` ou `Pipfile.lock`; sem versão, usa a 3.12.
- Dependências: lê `pyproject.toml`, `requirements.txt` ou `Pipfile`.
- `vercel.json` não é obrigatório; o do projeto só envia cabeçalhos de
  segurança (contra moldura e tipo trocado). A CSP dele só tem
  `frame-ancestors`: uma completa precisaria liberar o Turnstile.
- IP do cliente: `x-vercel-forwarded-for` é o cabeçalho que um proxy no meio
  não sobrescreve. A Vercel diz que sobrescreve o `x-forwarded-for` "to prevent
  IP spoofing"; a documentação não diz o que acontece com um
  `x-vercel-forwarded-for` enviado pelo cliente, nem fala de IPv6 (lido em
  27/12/2026).
- Plano Hobby: duração máxima 300 s, 2 GB de memória, corpo de 4,5 MB.
- **Firewall: só o Brasil acessa o site** (regra criada pelo usuário no
  painel, 27/12/2026). Condição Country diferente de `BR`, ação Deny (403). A
  regra fica **só no painel da Vercel**, não no repositório; publicar ou
  desfazer (View Audit Log > Restore) não pede deploy. Conferido ao vivo: do
  Brasil, página, CSS e histórico respondem 200. Falta testar de fora.
- **403 no site inteiro não é o captcha:** o 403 dele vem só nos dois POST, em
  JSON com `captcha_necessario`. Ferramenta, agente na nuvem ou VPN fora do
  Brasil cai na regra do firewall.

**Upstash Redis** — lido na documentação em 26/12/2026 (testado ao vivo: seção 2):

- Biblioteca `upstash-redis` 1.10.0: fala por HTTP, recomendada para
  serverless; o cliente é criado fora do handler e reaproveitado.
- `from_env` lê `UPSTASH_REDIS_REST_URL` e `UPSTASH_REDIS_REST_TOKEN`; a
  integração da Vercel cria `KV_REST_API_URL` e `KV_REST_API_TOKEN`.
- Pipeline não é atômico; `MULTI` é.
- Conferido no código da biblioteca: `eval(script, keys, args)`, `multi()`,
  `lrange`, `expireat`; exceção `UpstashError`.
- Plano gratuito: 500 mil comandos por mês, 250 MB, sem cartão.

**Cloudflare Turnstile** — lido na documentação oficial em 27/12/2026:

- Validação: `POST https://challenges.cloudflare.com/turnstile/v0/siteverify`
  com `secret` e `response`; `remoteip` e `idempotency_key` são opcionais. O IP
  não é enviado (invariante 9). A resposta traz `success` e `error-codes`.
- Token de uso único, válido por 5 minutos, com até 2048 caracteres.
- `invalid-input-response`, `missing-input-response` e `timeout-or-duplicate`
  significam token ruim (403). Qualquer outro código é problema do site: 503 e
  log sem o token.
- O `api.js` tem de vir do endereço exato da Cloudflare.
- O tamanho `flexible` exige 300 px; abaixo disso, usar `compact`.
- As chaves de teste funcionam em qualquer endereço, inclusive `127.0.0.1`; a
  resposta delas não traz `action`.
- Plano gratuito: 20 widgets, 10 hostnames por widget, sem curinga, desafios
  ilimitados; não exige domínio na Cloudflare.
- Hostname `minha-sorte-seven.vercel.app` aceito (testado ao vivo; a
  documentação não diz). Endereço novo, como o de preview, precisa ser
  cadastrado no painel do widget. O servidor não confere o hostname: a
  restrição é a do painel.
- Conferir as chaves em produção sem gastar tentativa: POST com um
  `token_captcha` falso. 403 com `modo_captcha` `turnstile` = chaves certas;
  503 = problema na chave secreta ou na consulta.

## 7. Regras de domínio

Regras decididas pelo usuário: não alterar, remover ou acrescentar sem
perguntar a ele.

### 7.1 Termos

- **Jogada:** o giro dos 3 rolos em uma etapa.
- **Tentativa:** uma única jogada na primeira etapa e, só se sair trio nela,
  uma única jogada na segunda. Sem trio na primeira, a tentativa acaba ali
  (decisão do usuário, 26/12/2026; substitui "todos jogam as duas" da
  especificação original).
- **Trio:** 3 símbolos iguais na mesma jogada. Qualquer trio vale nas duas
  etapas. Dois iguais não têm tratamento especial.
- Os rolos giram e param um de cada vez, primeiro na etapa 1, depois na 2, se houver (a
  animação é do navegador; o resultado já veio pronto do servidor).

### 7.2 Símbolos

| Etapa | Símbolos em cada rolo | Combinações |
|---|---|---|
| 1 | tucano, guaraná, onça | 3 × 3 × 3 = 27 |
| 2 | tucano, guaraná, onça, arara, trevo | 5 × 5 × 5 = 125 |

Plurais: tucanos, guaranás, onças, araras, trevos.

Onde: `src/models/regras/simbolos.py`. Identificadores em ASCII (`tucano`,
`guarana`, `onca`, `arara`, `trevo`) porque vão no JSON e viram nome de arquivo
SVG.

### 7.3 Categorias

Exatamente 4, uma por `Resultado`. Não existe trio só na segunda etapa.

| Categoria | Condição |
|---|---|
| Sorte raríssima | Trio nas duas etapas, com o mesmo símbolo |
| Muita sorte | Trio nas duas etapas, com símbolos diferentes |
| Com sorte | Trio na etapa 1 e nenhum na 2 |
| Sem sorte | Sem trio na etapa 1 (a 2 não é jogada) |

Onde: `src/models/regras/classificacao.py`. `Resultado` tem os
identificadores e `Categoria` os nomes exibidos; `Resultado.categoria` liga os
dois.

### 7.4 Probabilidades

Contagem em 27 × 125 = 3.375 casos. Sem trio na primeira etapa a tentativa
acaba ali, então cada uma dessas 24 jogadas vale por 125 casos.
`tests/test_regras.py` percorre as 399 tentativas possíveis com esses pesos e
confere as contagens (invariante 17).

| Resultado | Casos | Chance | Aproximação | Etapa 1 | Etapa 2 |
|---|---|---|---|---|---|
| Sorte raríssima | 3 | 0,09% | 1 a cada 1.125 (exato) | 11,1% (1 a cada 9) | 0,8% (1 a cada 125) |
| Muita sorte | 12 | 0,36% | cerca de 1 a cada 281 | 11,1% (1 a cada 9) | 3,2% (cerca de 1 a cada 31) |
| Com sorte | 360 | 10,7% | cerca de 1 a cada 9 | 11,1% (1 a cada 9) | 96% (24 a cada 25) |
| Sem sorte | 3.000 | 88,9% | 8 a cada 9 (exato) | 88,9% (8 a cada 9) | não jogada |

- Formato: vírgula decimal; as duas categorias raras com 2 casas, as demais
  com 1. Na aproximação, "cerca de" só quando ela não é exata.
- A etapa 2 de "raríssima" é a chance de repetir **o mesmo** trio (1/125); a de
  "muita sorte" é a de um trio **diferente** do primeiro (4/125).
- Os valores de "sem trio" (88,9% e 96%) são só a conta: não aparecem na tela
  nem existem no código, porque quem não formou trio lê a chance de formar,
  11,1% na etapa 1 (`CHANCE_TRIO_NA_PRIMEIRA`) e 4%, 1 a cada 25, na etapa 2
  (`CHANCE_TRIO_NA_SEGUNDA`, qualquer trio).
- Nunca mostrar ao usuário frações, multiplicações nem combinações.
- Onde: `src/models/regras/probabilidades.py`. Os textos são os literais do
  usuário, não gerados por fórmula. O teste confere o arredondamento "meio para
  cima" e que "cerca de" só aparece quando a aproximação não é exata, com erro
  abaixo de 5%.

### 7.5 Textos da tela de resultado

Mostrar a probabilidade do resultado da própria pessoa; em "sem sorte", a
chance de **ganhar** (formar o trio), nunca a de perder (pedido do usuário,
26/12/2026). Nunca citar ou comparar outras categorias. Manter as aspas nos nomes das categorias. Os
textos vêm do servidor (`linhas_resultado` em `src/views/textos.py`).
`{apelido}` é o apelido,
`{s1}`/`{s2}` o plural do símbolo do trio.

| Resultado | Linha 1 | Linha 2 | Linha 3 |
|---|---|---|---|
| Raríssima | `{apelido}, você tirou "sorte raríssima"!` | `Foram 3 {s1} na primeira etapa e 3 {s1} de novo na segunda.` | `A chance de formar o mesmo trio duas vezes era de apenas 0,09% (1 a cada 1.125 tentativas).` |
| Muita sorte | `{apelido}, você tirou "muita sorte"!` | `Foram 3 {s1} na primeira etapa e 3 {s2} na segunda.` | `A chance de formar dois trios diferentes era de apenas 0,36% (cerca de 1 a cada 281 tentativas).` |
| Com sorte | `{apelido}, você está "com sorte"!` | `Foram 3 {s1} na primeira etapa.` | `A chance de formar um trio só na primeira etapa era de apenas 10,7% (cerca de 1 a cada 9 tentativas).` |
| Sem sorte | `{apelido}, você está "sem sorte".` | `Nenhum trio se formou na primeira etapa.` | `A chance de formar um trio na primeira etapa era de 11,1% (1 a cada 9 tentativas).` |

"Sem sorte": sem exclamação e sem a palavra "apenas". Nenhum texto pode criar
expectativa (invariante 5).

**Passagem para a segunda etapa:** com trio na primeira, a tela mostra um aviso
antes da segunda jogada (`linhas_passagem` em `src/views/textos.py`). Ele não
antecipa nada da segunda:

- `Parabéns, {apelido}! Você passou para a segunda etapa.`
- `Saíram 3 {s1}. Agora é a prova real: uma única jogada, com 5 símbolos em cada rolo em vez de 3.`

### 7.6 Detalhe por etapa

Em todas as categorias, botão **"Qual era a minha chance em cada etapa?"**. Ele
abre só duas linhas, na unidade "jogadas", com os números da 7.4. É sempre a
chance de **ganhar** em cada etapa, mesmo para quem não formou trio; não voltar
à chance de perder. Cada frase diz de que é a chance (pedidos do usuário).

| Resultado | Primeira linha | Segunda linha |
|---|---|---|
| Raríssima | `Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).` | `Segunda etapa: a chance de repetir o mesmo trio era de 0,8% (1 a cada 125 jogadas).` |
| Muita sorte | `Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).` | `Segunda etapa: a chance de formar um trio diferente era de 3,2% (cerca de 1 a cada 31 jogadas).` |
| Com sorte | `Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).` | `Segunda etapa: a chance de formar um trio era de 4% (1 a cada 25 jogadas).` |
| Sem sorte | `Primeira etapa: a chance de formar um trio era de 11,1% (1 a cada 9 jogadas).` | `Segunda etapa: não foi jogada, porque não saiu trio na primeira.` |

Onde: `linhas_detalhe` e `_SEGUNDA_ETAPA` em `src/views/textos.py`.

### 7.7 Histórico

- As últimas 20 tentativas **do dia**, da mais recente para a mais antiga, de
  todas as categorias: quem não forma trio também aparece.
- Zera à meia-noite (7.10).
- De cada navegador, só entra a 1ª tentativa do dia; as seguintes não entram,
  mesmo com trio (7.8; decisão do usuário, 26/12/2026).
- Empate de horário: vale a ordem de registro no servidor.
- O navegador atualiza a cada 10 s, só com a aba visível, e não atualiza
  durante a animação de quem está jogando (detalhes de tela →
  `CONTEXTO_DESIGN.md`, 4.4).
- Tempo decorrido ao lado de cada item ("há 2 min").
- O armazenamento guarda dados (apelido, `etapa1`, `etapa2` ou null, `momento`); a
  frase é montada na leitura (`item_do_historico`), para os textos terem uma
  fonte só. Item inválido é pulado.
- A tela escolhe o desenho do trio reconhecendo o plural na frase
  (`SIMBOLO_DO_PLURAL` em `public/js/historico.js`), porque o contrato da API
  (seção 5) não manda o símbolo. Mudou um plural ou a forma da frase: confira
  esse arquivo.

Frases (`{apelido}` e plurais da 7.2; onde: `frase_historico` em
`src/views/textos.py`):

| Resultado | Frase |
|---|---|
| Raríssima | `{apelido} tirou "sorte raríssima": 3 {s1} nas duas etapas` |
| Muita sorte | `{apelido} tirou "muita sorte": 3 {s1} e depois 3 {s2}` |
| Com sorte | `{apelido} está "com sorte": 3 {s1} na primeira etapa` |
| Sem sorte | `{apelido} está "sem sorte"` |

### 7.8 Limites de tentativas

| Tentativa no dia | Comportamento |
|---|---|
| Entrada ("Continuar"), antes de a máquina aparecer | Captcha, uma vez por dia e por navegador |
| 1ª | Joga e aparece no histórico, com ou sem trio |
| 2ª em diante | Joga normalmente, mas não aparece no histórico |
| 21ª, 41ª, 61ª e daí a cada 20 | Exige captcha antes de sortear |
| Acima de 100 pelo mesmo IP | Bloqueia até a meia-noite, com mensagem clara |

- Histórico: conta por **navegador** (cookie, invariante 10).
- Captcha da entrada: recarregar a página ou trocar o apelido no mesmo dia não
  pede de novo. Decisão do usuário (27/12/2026), como o intervalo de 20: não
  voltar a 10.
- Captcha no jogo (21ª, 41ª, 61ª...): conta só pelo **navegador**; o IP só
  serve para o bloqueio. Decisão do usuário (27/12/2026): o captcha aparece
  apenas na entrada e uma vez a cada 20 jogadas. Não voltar a pedi-lo pela
  conta do IP: aparelhos no mesmo Wi-Fi somam as jogadas, e ele aparecia antes
  da hora (relato do usuário no celular: 4ª e 15ª; reproduzido em simulação
  com um PC no mesmo IP). Não abre brecha:
  apagar os cookies cria um navegador novo, e a 1ª jogada de todo navegador já
  exige captcha.
- A confirmação da entrada só libera a **1ª** tentativa do dia do navegador.
  Se valesse para as outras, um captcha liberaria o dia inteiro.
- A 1ª tentativa sem a prova (invariante 11) e sem token é recusada (403) e não
  conta: pular a entrada pelo F12 não adianta.
- Virada da meia-noite com a página aberta: a prova de ontem não vale; a 1ª
  tentativa do dia novo pede o captcha no jogo, e confirmar ali também vale
  como entrada.
- `limites.avaliar` recebe `captcha_ok` (token válido neste pedido) e
  `captcha_da_entrada` (prova de hoje).
- Contagens zeram à meia-noite (7.10).
- A 101ª tentativa do mesmo IP já é bloqueada; captcha não libera.
- "Mesmo IP": no IPv4, o endereço; no IPv6, o bloco /64, que uma casa costuma
  receber inteiro. Onde: `_origem` em `identificacao.py`.
- Tentativa recusada (captcha faltando ou inválido, bloqueio) não conta.
- Onde: `src/models/regras/limites.py`, repetido no Lua de
  `src/models/dados/upstash.py`.
- O contador da tela (`public/js/contador.js`) só mostra: o número vem do
  servidor e é lembrado no `localStorage` (`ms_contador`) com a data de
  Brasília. A 1ª tentativa do dia não entra na conta: o rótulo é "Jogadas fora
  do histórico", escondido até ela terminar, e o número mostrado é o do
  servidor menos 1. Não limita nada. Desenho: `CONTEXTO_DESIGN.md`, 4.2.
- Aviso do histórico, fixo em `public/index.html` (`aviso-historico`), em
  pop-up só quando a 1ª tentativa do dia sai sem trio, literal:
  - `As próximas jogadas de hoje não vão aparecer no histórico.`
  - `Só a primeira do dia aparece em “Últimos resultados”, e a sua já está lá. As outras são apenas contadas, abaixo do botão “Jogar”.`
  - botão `OK`
- Aviso exibido em todo resultado, literal (`AVISO_LIMITE`
  em `src/views/textos.py`):
  - `Só a primeira tentativa do dia aparece no histórico. Você pode continuar jogando, mas as outras não aparecem nele.`
  - `Jogar mais vezes não muda a chance de cada tentativa: ela é sempre a mesma.`
- Limitação aceita: aba anônima, outro aparelho ou VPN reiniciam a contagem
  por navegador. Não criar login para resolver.

### 7.9 Apelido

- De 2 a 20 caracteres: letras, números, espaço, ponto, hífen e sublinhado.
- Letras = qualquer letra Unicode; números = dígitos decimais.
- Antes de validar, normaliza: NFC, `strip` e espaços repetidos viram um.
  Onde: `src/models/regras/apelido.py`.
- `validarApelido` em `public/js/identificacao.js` é uma cópia da regra, só
  para responder rápido na tela; quem decide é o servidor. Mudou
  `apelido.py`: mude lá também.
- Recusa os caracteres invisíveis U+115F, U+1160, U+3164 e U+FFA0
  (`_LETRAS_INVISIVEIS`), porque passam em `isalpha()`.
- **Filtro de palavrões** (decisões do usuário, 27/12/2026): lista própria, em
  português, inglês e espanhol; não acrescentar outras línguas. Recusa
  palavrões, termos sexuais explícitos e ofensas a grupos; xingamento leve
  ("idiota", "burro") passa. Outros alfabetos continuam aceitos.
  Onde: `filtro_apelido.py` e `palavras_bloqueadas.py`.
  - Roda só no servidor; a recusa (`apelido_bloqueado`) não conta tentativa.
  - Quatro grupos: `TRECHOS` (em qualquer lugar da palavra), `PALAVRAS`
    (palavra inteira), `SOZINHAS` (só o apelido inteiro: "Rola" não, "Rola
    Bola" sim; acompanhada, só recusa se tiver número no lugar de letra: "Ana
    r0la") e `SO_COM_NUMERO` (passa escrita normalmente, "João Pinto", mas não
    com número no lugar de letra, "p1nto").
  - "Pica" é recusada também acompanhada ("Ana pic4"), por pedido do usuário de
    apertar o filtro (27/12/2026). Exceções em `_INOCENTES`: Pica-Pau,
    Pica-Flor, Pica-Peixe e Kona.
  - "Meu", "meus", "minha" ou "minhas" seguido de qualquer palavra é recusado,
    mesmo sem ofensa ("Meu amor", "Minha Sorte"): pedido do usuário
    (27/12/2026). Colado, vale para "minha..."; "meu..." só nas formas da lista,
    porque "Meury" e "Meurer" são nomes. Onde: `_tem_posse`.
  - Cobre acento, maiúscula, número no lugar de letra, letra repetida, letras
    separadas, enfeite nas pontas ("xxputaxx", "puta123"), troca por som em
    palavras de 4 letras ou mais (c/k/q, u/v, i/y, f/ph, s/z, qu/k, x/ch:
    "pika", "phoda", "pvta"; o "z" da lista não aceita "s", porque "Nasi" é
    sobrenome) e letras iguais na tela de outros alfabetos ("ᴘɪᴄᴀ", "𝐏𝐈𝐂𝐀").
  - Armadilhas: "1" no fim não vale por "l" ("Ana1" não é "anal") e "10" é
    número ("Cara10" não é "caraio"). Letra solta no fim só se junta se for
    vogal minúscula a/e/o ou 4/3/0 ("pic a", "pic 4"); "Wan K.", "ana l" e
    "Shi 7" passam. O texto é lido cortado nas maiúsculas ("AnaPuta") e sem
    cortar ("picA"); os `TRECHOS` no meio da palavra só são procurados no
    cortado, porque "LiviaDaoud" emenda "viadao".
  - Na dúvida, não recusar nome real. Palavra nova: conferir se não é nome ou
    parte de nome ("Porras", "Maricá", "Fodé" e "Kike" passam de propósito) e
    pôr o caso em `tests/test_filtro_apelido.py`.
  - Medido em 27/12/2026: 0 recusas nos nomes mais comuns do IBGE (cerca de 19
    mil), inclusive com número ou inicial depois, e 15 em 86.008 sobrenomes do
    mundo, todos iguais a um palavrão ("Fuck", "Pica").
  - Limitações aceitas: passam "PIC A" (vogal maiúscula solta parece inicial) e
    trocas raras; são recusados por engano casos raros como "Korn4" e
    "Zapata0".
  - Bibliotecas prontas foram testadas e descartadas (wiqaya, glin-profanity,
    ValX, badwords-py): recusam "João Pinto" e "Aranha" ou deixam passar
    ofensas comuns em português.
- A entrada ("Continuar") confere também o captcha (7.8).
- Não pedir data de nascimento, e-mail nem qualquer outro dado.
- Antes de jogar, a tela avisa: `Seu apelido e o resultado da sua primeira tentativa do dia aparecem no histórico público.`
  (em `public/index.html`, `#aviso-privacidade`; conferido por
  `tests/test_tela.py`).

### 7.10 Dia e meia-noite

"Hoje" é a data no fuso **America/Sao_Paulo**. Histórico, contagens e HMAC do
IP expiram à meia-noite desse fuso (invariante 16). Onde:
`src/models/regras/dia.py`; a virada é testada em `tests/test_api.py`.

### 7.11 Fora do escopo

Login, ranking, apostas, prêmios, anúncios, data de nascimento, categoria
para dois símbolos iguais, simulação de várias jogadas e estatísticas de
outros dias. Pedir ao usuário antes de qualquer coisa parecida.

### 7.12 Versões

- Número no formato `maior.menor`.
- **Versão nova:** item no topo da lista de `public/versoes.html` e o número no
  rodapé de `public/index.html` e de `public/versoes.html`. Os números são fixos
  no HTML: `tests/test_tela.py` falha se um dos três ficar diferente.
- Um resumo de uma frase por versão, só do que o jogador percebe. Não citar
  captcha nem limite de tentativas (`CONTEXTO_DESIGN.md`, 7.4).
- Versões: 1.0, lançamento (tudo antes do som); 1.1, som; 1.2, rodapé e página
  de versões.

## 8. Decisões de arquitetura e invariantes

O código cita estes números em comentários ("invariante 8"). Não renumere. As
invariantes 1 a 6 são os princípios invioláveis do usuário.

1. **Rolos independentes.** Nenhum rolo, etapa ou tentativa influencia outro:
   cada rolo é sorteado sozinho, sem olhar os demais nem o passado. A primeira
   etapa só decide se a segunda acontece, nunca o que sai nela. Onde:
   `src/models/regras/sorteio.py`. O teste com espião em `secrets.choice`
   (vale para as invariantes 1 a 3) exige exatamente 3 chamadas por etapa
   jogada, sobre a lista completa dela (6 com trio na primeira, 3 sem).
2. **Mesma chance para todos os símbolos de uma etapa.** Sorteio com
   `secrets.choice` sobre a lista exata da etapa (7.2), sem repetição de
   símbolo na lista. Onde: `src/models/regras/sorteio.py`.
3. **O código nunca ajusta, favorece ou dificulta um resultado.** Nada de
   sortear de novo, filtrar ou condicionar a contagem, histórico ou apelido.
   Onde: `src/models/regras/sorteio.py`.
4. **O sorteio acontece só no servidor.** O navegador apenas anima o que
   recebeu.
5. **Textos não criam expectativa nem induzem a jogar de novo.** Proibido
   "quase", "foi por pouco", "na próxima vai" ou equivalentes.
6. **Não é competição.** Sem ranking, pontuação ou desempate.
7. **Sem estado no processo.** Na Vercel as funções não mantêm estado: nada de
   histórico ou contagem em variável global ou arquivo local. Tudo no Redis.
   Onde: `src/controllers/dependencias.py` (memória só com
   `MINHA_SORTE_DADOS=memoria`; sem Redis configurado → 503).
8. **Contagens atômicas no Redis**, para que cliques simultâneos não burlem o
   limite. Onde: Lua em `upstash.py` (espelha `limites.avaliar`); `Lock` em
   `memoria.py`; testes de simultaneidade em `tests/test_api.py`.
9. **IP nunca em texto.** Guardar só um HMAC com chave secreta, que expira à
   meia-noite. Onde: `src/models/regras/identificacao.py`.
10. **Navegador identificado por código aleatório em cookie assinado**, com
    HttpOnly, Secure e SameSite. Cookie alterado é recusado, assim como código
    com ponto, para a prova do captcha (invariante 11) não servir de cookie de
    navegador. Onde: `identificacao.py` e `src/controllers/navegador.py`.
11. **Token do captcha validado no servidor.** Onde:
    `src/models/externos/captcha.py`; teste: `tests/test_captcha.py`.
    A prova da entrada é o cookie `ms_captcha` (HttpOnly, Secure, SameSite=Lax,
    1 dia): HMAC de `captcha.<dia>.<código do navegador>` com a `CHAVE_COOKIE`.
    Copiada para outro navegador ou outro dia, não confere. Cookie e não Redis
    para a entrada não gastar comando do plano gratuito. Onde:
    `provar_captcha` e `captcha_provado` em `identificacao.py`.
12. **Apelido sempre exibido como texto** (`textContent`), nunca como HTML.
    Teste: `tests/test_tela.py` proíbe `innerHTML` e semelhantes no JS.
13. **Segredos só em variáveis de ambiente.** O `.env` não vai para o Git;
    nenhum valor de segredo em código ou documentação.
14. **Redis falhou → mensagem amigável e não sorteia.** Onde: `src/main.py`
    trata `ErroDeDados`, `ErroDeConfiguracao` e `ErroDeCaptcha` (falha na
    consulta à Cloudflare) com 503. Se a falha é ao gravar
    o histórico, já depois do sorteio, `src/controllers/tentativas.py`
    responde 503 `indisponivel`, devolve o cookie novo e não mostra o
    resultado; a tentativa fica contada. Teste:
    `test_falha_ao_gravar_historico_responde_indisponivel_com_cookie`.
15. **Regras puras sem rede.** `src/models/regras/` não importa FastAPI, Redis
    nem nada de rede: as regras do jogo são testadas sem rede. Teste:
    `test_regras_nao_importam_rede_nem_outras_camadas` (com `ast`: só
    biblioteca padrão sem módulos de rede, ou import relativo de nível 1).
16. **"Hoje" é America/Sao_Paulo.** Toda data de dia e toda expiração usam
    esse fuso (7.10).
17. **Números exibidos têm uma fonte só no código**, e um teste confere que
    batem com as contagens da 7.4. Onde:
    `src/models/regras/probabilidades.py`; teste: `tests/test_regras.py`.
18. **`public/` não é montada com `app.mount()`**: a Vercel a serve direto.
    Onde: `src/main.py`; teste: `tests/test_estrutura.py`. Só
    `ferramentas/servidor_local.py` monta `public/`, no PC.
19. **Tentativa inteira sorteada e registrada antes da resposta**, para que
    ninguém desista ao ver a primeira etapa. Onde: `sortear_tentativa` sorteia
    a segunda junto, se houver; `src/controllers/tentativas.py` registra antes
    de responder. A tela só mostra a segunda no segundo clique (`pendente` em
    `public/js/app.js`), sem falar de novo com o servidor. Consequência aceita:
    nesse intervalo, o histórico dos outros visitantes já traz a tentativa, e
    recarregar a página pula a animação da segunda etapa.
20. **O histórico não expõe IP, código do navegador nem identificador.** Onde:
    `item_do_historico` em `src/views/respostas.py`.
21. **Dependências só em `requirements.txt` (produção) e
    `requirements-dev.txt` (testes), com versão fixada.** Sem
    `pyproject.toml`: a Vercel também lê esse arquivo, e duas fontes de
    dependência abrem dúvida sobre qual vale. Versão do Python em
    `.python-version`.
22. **Branch `main` é a produção**; desenvolvimento usa o preview da Vercel.
23. **Sem commit, deploy ou instalação de serviço externo sem avisar o
    usuário.**
24. **Nenhuma rota aceita símbolos, categoria ou resultado vindos do
    navegador**, e campo extra na entrada é recusado. Onde: `PedidoTentativa`
    com `extra="forbid"`; teste: `tests/test_api.py`.

## 9. Armadilhas já descobertas

**Ambiente Windows**

- **`localhost` pode não abrir o servidor local.** O uvicorn escuta só em
  `127.0.0.1` (IPv4), e o navegador pode tentar `localhost` pelo IPv6 (`::1`).
  Medido em 26/12/2026: `127.0.0.1` respondeu 200, IPv6 não conectou. Use
  http://127.0.0.1:8000. O `print` do servidor usa `flush=True`: sem isso a
  mensagem não aparecia no terminal e parecia que nada tinha subido.
- **Programa instalado com o VS Code aberto não aparece nos terminais dele.**
  O VS Code guarda o PATH de quando abriu e os terminais herdam essa cópia. Em
  26/12/2026 o Git foi instalado com o VS Code já aberto e o PowerShell dizia
  "O termo 'git' não é reconhecido", embora `C:\Program Files\Git\cmd`
  estivesse no PATH do sistema. Solução: fechar o VS Code por completo e abrir
  de novo. Paliativo na sessão:
  `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')`.
- **Ativar o `.venv` pode falhar por `ExecutionPolicy`.** Os comandos da
  seção 3 chamam `.\.venv\Scripts\python.exe` direto e evitam o problema.
- **O Windows não traz a base de fusos horários:**
  `ZoneInfo("America/Sao_Paulo")` dá `ZoneInfoNotFoundError`. O pacote
  `tzdata` está no `requirements.txt`.

**Navegador**

- **O navegador só libera som depois de um gesto da pessoa.** Por isso
  `som.preparar()` roda dentro do clique em "Jogar", antes do `await` da
  resposta; o Safari recusa se for depois. Falha ou falta de Web Audio deixa o
  jogo mudo, sem erro na tela.

**Bibliotecas e testes**

- **O widget do Turnstile pode aprovar sem clique.** Se a tela mostrasse outro
  widget logo após um token recusado, repetiria o pedido sem parar. Por isso
  mostra o erro e espera um novo clique em "Continuar" ou "Jogar"
  (`falharCaptchaDaEntrada` e `falharCaptchaDoJogo` em `public/js/app.js`).
- **`hmac.compare_digest` com `str` não ASCII dá `TypeError`** (um cookie
  adulterado virava erro 500). `identificacao.verificar` compara em bytes.
- **O `upstash-redis` reenvia a requisição sozinho**, o que contaria a
  tentativa duas vezes se a resposta se perdesse. O cliente usa
  `rest_retries=0` (`upstash.py`).
- **A `upstash-redis` 1.10.0 cria o cliente HTTP com `timeout=None` e não tem
  opção para mudar.** O `upstash.py` ajusta o cliente interno
  (`_redis._http._client.timeout`). Ao atualizar a biblioteca, rode
  `tests/test_upstash.py`: ele falha se esse caminho mudar. Os 5 s valem por
  etapa (conectar, cada leitura), não para o total. Se o tempo acaba depois de
  o Redis contar, a tentativa fica contada sem sorteio.
- **O Starlette avisa para usar `httpx2` no `TestClient`**, mas o `httpx` não
  pode ser desinstalado: o `upstash-redis` depende dele (medido com
  `pip check`).
- **`curl` no Git Bash manda acentos na codificação errada** ("error parsing
  the body"). Para testar à mão, mande o corpo de um arquivo UTF-8 com
  `--data-binary @arquivo`.

## 10. Pendências e limitações

Todas as fases estão concluídas; o passo a passo do deploy está no `README.md`.

**A confirmar** (opcionais: o usuário deu a segurança por suficiente em
27/12/2026):

- Testar ao vivo no Upstash o bloqueio da 101ª por IP, cliques simultâneos e a expiração à meia-noite.
- Confirmar na Vercel que `X-Forwarded-For` e `X-Vercel-Forwarded-For` enviados
  pelo navegador não valem: um `fetch` no console (F12) pode mandar os dois, e
  o código confia neles. Fora da Vercel, podem ser forjados.
- Conferir no painel do Turnstile se só o endereço do site está cadastrado: o
  servidor não confere o hostname.
- Depois do deploy, ver ao vivo o captcha na entrada e na 21ª jogada.
- Conferir no celular, com o PC na mesma rede, que o captcha no jogo só vem na
  21ª jogada do aparelho (7.8).

**Limite de 100 por IP mantido** (decisão do usuário, 27/12/2026, na divulgação
pelo Instagram); não propor aumento. Consequência aceita: pessoas diferentes no
mesmo IPv4, comum no 4G/5G, somam as jogadas. O endereço `vercel.app` só responde
em IPv4 (sem registro AAAA, consultado em 27/12/2026).

**Alvo da proteção** (decisão do usuário, 27/12/2026): não dar para burlar pelo
F12 do navegador. Robô e ataque dedicado ficam de fora; não propor outras
regras no firewall da Vercel além da do país (seção 6). Por isso é aceito: IP
bloqueado ou navegador que deve o captcha ainda roda o script Lua a cada POST;
`token_captcha` falso consulta a Cloudflare antes do limite por IP; grafias com
`%` do endereço do histórico (`/api/%68istorico`) têm cache próprio na CDN.

**Limitações aceitas:** o filtro de apelidos não pega tudo (7.9); contagem por navegador reinicia em aba anônima, outro
aparelho ou VPN (7.8). Com o captcha na entrada, se a Cloudflare estiver fora
do ar ou um bloqueador impedir o widget, a pessoa não entra; vale também para
endereço não cadastrado no painel do Turnstile, como o de preview (seção 6).
Navegador que bloqueia cookies confirma o captcha em toda jogada, porque cada
pedido parece um navegador novo. Com o site só para o Brasil (seção 6), busca
do Google e prévia de link podem falhar, e quem usa VPN é julgado pelo país da
VPN.

**Observação de ambiente:** o projeto está dentro do OneDrive, que sincroniza
o `.venv/` (milhares de arquivos). Se a sincronização atrapalhar, avaliar com
o usuário.

## 11. Ferramentas de desenvolvimento

| Ferramenta | O que faz |
|---|---|
| `ferramentas/servidor_local.py` | Sobe a API e `public/` no PC, em http://127.0.0.1:8000 (comando na seção 3) |

Regra: antes de escrever um script de apoio, procure aqui. Tarefa que se
repete vira comando novo num arquivo de ferramentas existente, não arquivo
novo, e ganha linha nesta tabela.

## 12. Como manter este arquivo

- **Memória de trabalho, não histórico:** guarda o que vale hoje; o histórico
  é o git.
- **Edite no lugar:** regra alterada é reescrita e o texto antigo sai. Nada de
  "ATUALIZAÇÃO" ou "antes era". Se alguém tenderia a voltar à regra antiga,
  deixe "não volte a X: motivo".
- **Uma data só:** troque "Atualizado em" a cada edição. Outras datas só em
  medidas e em decisões do usuário.
- **Cada fato num lugar só:** fato visual vai para o `CONTEXTO_DESIGN.md`; o
  outro arquivo aponta.
- **Números de seção e de invariante nunca mudam.** Item novo pega o próximo
  número livre; item que deixou de valer vira `N. (retirada: motivo)`.
- **Forma de cada item:** regra → por quê → onde → medido. Linhas curtas.
- **Nenhum segredo:** só o nome da variável e para que serve.

| Mudou… | Seção |
|---|---|
| O que o projeto faz / número medido de volume ou tempo | 2 |
| Comando para rodar ou verificar | 3 (e o bloco "Comandos" do `AGENTS.md`) |
| Arquivo criado, removido ou com papel novo | 4 |
| Rota, comando ou saída exposta | 5 |
| Comportamento de API ou serviço externo descoberto ou medido | 6 |
| Regra de negócio | 7, na subseção do assunto |
| Algo que todo código precisa respeitar | 8 (invariante) |
| Tempo perdido com um problema | 9, no tema |
| Pendência nova ou resolvida (resolvida sai) | 10 |
| Script de apoio novo ou removido | 11 |

Mudou aparência ou houve pedido de layout do usuário → `CONTEXTO_DESIGN.md`.
O `README.md` só muda quando muda **o que o projeto faz** ou **como se usa**.
