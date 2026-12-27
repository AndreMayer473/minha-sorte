# Minha Sorte — contexto de design

**Atualizado em:** 27/12/2026

> **O que é este arquivo.** A memória do **design** do projeto: como as telas e
> as saídas se parecem **hoje**, por quê, e as decisões do usuário que não
> podem ser desfeitas. Consulta obrigatória antes de **criar algo novo** (deve
> parecer irmão do que existe) ou **ajustar algo existente** (sem desfazer uma
> decisão já pedida). **Não é histórico:** o histórico é o git.
>
> **Como usar.** Procure pelo título da seção ou por uma palavra e leia só o
> trecho. A programação mora em [`CONTEXTO_CODIGO.md`](CONTEXTO_CODIGO.md).
>
> **Mantenha-o atualizado editando no lugar** — regras na seção 8.

| Seção | Assunto |
|---|---|
| 1 | Princípios |
| 2 | Identidade visual (provisória) |
| 3 | Componentes |
| 4 | O desenho de cada entrega (4.1 página do jogo · 4.2 máquina e animação · 4.3 resultado e efeitos · 4.4 histórico · 4.5 avisos e erros · 4.6 receita para uma entrega nova · 4.7 perguntas frequentes · 4.8 página de versões · 4.9 divulgação) |
| 5 | Interface |
| 6 | Armadilhas visuais já descobertas |
| 7 | Decisões vigentes do usuário |
| 8 | Como manter este arquivo |

**Estado:** a máquina segue o esboço do usuário (caça-níquel dourado, 7.1); o
que não está na seção 7 é **provisório**. A tela em `public/`, com os dois
passos (4.1), a máquina, os ícones vetoriais e o histórico com destaque, está
pronta para teste local.

---

## 1. Princípios

Valem para toda tela. Não renumere: são citados ("princípio 6").

1. **Celular primeiro.** O desenho parte de uma tela de 360 px de largura; no
   computador é a mesma coluna, centralizada. A maior parte do acesso será
   pelo celular (7.1).
2. **Simples e calmo, sem cara de jogo viciante.** A máquina tem aparência de
   caça-níquel (7.1), mas sem luzes piscando, sem contagem regressiva, sem
   chamada para jogar de novo. O som não dá pista do resultado (4.2). Depois do
   resultado, o botão volta a dizer só "Jogar" (nunca "Jogar de novo" ou
   "Tente outra vez"). Textos: invariante 5 do `CONTEXTO_CODIGO.md`.
3. **Cor nunca é o único canal de informação.** A categoria sempre aparece
   escrita; cada símbolo tem nome visível embaixo do desenho.
4. **Contraste mínimo WCAG AA:** 4,5:1 para texto e 3:1 para bordas de campo e
   indicadores de foco. Valores medidos na seção 2.
5. **Tudo funciona pelo teclado.** Ordem de Tab natural, foco sempre visível
   (contorno de 3 px na cor de foco); Enter no campo de apelido continua para a
   máquina (não joga).
6. **Respeita `prefers-reduced-motion`.** Sem giro, sem alavanca e sem
   confete; os símbolos aparecem direto, na mesma ordem (4.2).
7. **Cores, fontes, espaçamentos e raios só em variáveis CSS** (`:root`).
   Nenhum valor solto no CSS dos componentes.
8. **Animação separada da lógica.** Um módulo JS só anima o que recebe; a
   lógica da tela (pedir, aguardar, mostrar) fica em outro. O sorteio é do
   servidor (invariante 4 do código).
9. **Sem emojis, som novo ou identidade visual definitiva sem consultar o
   usuário.** O som que existe está na 4.2; o coração do rodapé, pedido pelo
   usuário, é SVG (7.1).
10. **Símbolos em SVG de estilo plano, com duas tonalidades** (`viewBox` de
    96), um arquivo por símbolo (`public/img/simbolos/<nome>.svg`), para trocar
    sem mexer no código.
11. **Apelido sempre como texto**, nunca como HTML (invariante 12 do código).
12. **Alvos de toque com pelo menos 48 × 48 px** e campos de texto com fonte de
    pelo menos 16 px (abaixo disso o Safari do iPhone dá zoom sozinho ao tocar
    no campo).
13. **Leitores de tela recebem o resultado só no fim da animação**, numa área
    `aria-live="polite"`. Os rolos girando ficam ocultos para eles
    (`aria-hidden`) até parar.

## 2. Identidade visual (provisória)

Página verde-escura em degradê radial, com cartões claros com sombra sobre ela,
um verde-petróleo como cor de ação nos cartões e a máquina dourada no centro,
com o botão "Jogar" vermelho. Os confetes têm cores próprias. O dourado do
gabinete está nas cores do próprio `img/maquina.svg`.

| Variável CSS | Hex | Uso |
|---|---|---|
| `--cor-pagina` / `--cor-pagina-clara` | `#0E3529` / `#1D5F4C` | Degradê radial da página (clara no centro); `theme-color` é a escura |
| `--cor-sobre-pagina` / `--cor-sobre-pagina-suave` | `#FFFFFF` / `#CFE3DB` | Texto direto sobre a página: contador, linha da etapa e, na clara, links; na suave, também o traço do rodapé |
| `--cor-titulo` | `#F6D680` | Título do site, pontos do contador, contorno das janelas na "sorte raríssima" |
| `--cor-fundo` | `#F6F4EF` | Janelas dos rolos e medalhas de enfeite |
| `--cor-superficie` | `#FFFFFF` | Cartões, campo, medalhas, anel de foco, brilho da bola da alavanca |
| `--cor-texto` | `#1E2329` | Texto principal |
| `--cor-texto-suave` | `#545C68` | Texto secundário, "há 2 min", "sem sorte" no histórico |
| `--cor-borda` | `#DDD8CE` | Borda decorativa de cartões e medalhas; separador do histórico |
| `--cor-borda-campo` | `#7D776C` | Borda do campo de apelido; base do "Jogar" desativado |
| `--cor-primaria` | `#1E6B58` | "Continuar", botões de texto e secundário, topo do histórico, destaque de trio |
| `--cor-primaria-escura` | `#17533F` | "Continuar" ao passar o mouse ou apertar; início do degradê do histórico |
| `--cor-sobre-primaria` | `#FFFFFF` | Texto sobre a primária, o vermelho do "Jogar" e o topo do histórico |
| `--cor-foco` | `#1A5FB4` | Contorno de foco |
| `--cor-sorte-fundo` | `#E6F2EE` | Fundo de destaque de quem formou trio |
| `--cor-ouro` | `#9A6B00` | Borda das medalhas da "sorte raríssima" (exclusivo) |
| `--cor-ouro-fundo` | `#FBF1D6` | Item do histórico da "sorte raríssima" (exclusivo) |
| `--cor-ouro-janela` | `#FFDF80` | Fundo das janelas na "sorte raríssima" (exclusivo) |
| `--cor-aviso-fundo` / `--cor-aviso-texto` | `#FFF5DB` / `#6B4700` | Avisos (limite de 3, privacidade) |
| `--cor-erro` | `#B3261E` | Mensagens de erro |
| `--cor-jogar` / `--cor-jogar-clara` / `--cor-jogar-escura` | `#C62828` / `#D93A34` / `#8E1B1B` | Botão "Jogar" (degradê e base) e bola da alavanca |
| `--cor-placa` / `--cor-placa-texto` | `#2A1B04` / `#FFE9A6` | Placas com o nome do símbolo |
| `--cor-metal` / `--cor-metal-claro` / `--cor-metal-escuro` | `#C08A25` / `#FFF0B8` / `#7E540E` | Haste da alavanca |
| `--cor-desativado` / `--cor-desativado-texto` | `#D5D8D4` / `#4A5058` | Botão desativado durante a animação |
| `--cor-confete-1` a `--cor-confete-4` | `#1E6B58`, `#F2C94C`, `#E03131`, `#1971C2` | Só confetes |

Contraste medido em 26/12/2026 (fórmula WCAG 2; o coração, `#FF4B4B` no próprio
`img/coracao.svg`, em 27/12/2026):

| Par | Contraste |
|---|---|
| título / página clara · / página | 5,3:1 · 9,5:1 |
| texto sobre a página / clara · / escura | 7,5:1 · 13,5:1 |
| texto suave sobre a página / clara · / escura | 5,6:1 · 10,0:1 |
| coração do rodapé / página clara · / escura | 2,3:1 · 4,1:1 |
| branco / jogar clara · / jogar | 4,6:1 · 5,6:1 |
| texto da placa / placa | 13,9:1 |
| texto / superfície · texto suave / superfície | 15,8:1 · 6,8:1 |
| branco / primária · / primária escura | 6,4:1 · 9,0:1 |
| borda do campo / superfície | 4,4:1 |
| foco / superfície (anel claro) | 6,3:1 |
| texto / fundo de sorte · / fundo ouro | 13,8:1 · 14,1:1 |
| ouro / superfície | 4,7:1 |
| texto de aviso / fundo de aviso | 7,7:1 |
| erro / superfície | 6,5:1 |
| texto desativado / desativado | 5,7:1 |

Cores de estado (`--cor-erro`, aviso, ouro) não são usadas para outra coisa.

**Tipografia:** só fontes do sistema (não baixa nada, abre rápido no celular e
não custa nada). `--fonte-familia` (`system-ui, -apple-system, "Segoe UI",
Roboto, sans-serif`) no texto; `--fonte-titulos` (`Georgia, "Times New Roman",
serif`) no título do site, na primeira linha do resultado e no título do
histórico.

| Variável | Valor | Uso |
|---|---|---|
| `--fonte-base` | 1rem (16 px) | Texto, campo, botões |
| `--fonte-pequena` | 0,875rem | Placas, linha da etapa, "há 2 min", avisos |
| `--fonte-resultado` | 1,25rem | Botão "Jogar" e número do contador |
| `--fonte-titulo` | 1,5rem | Primeira linha do resultado e título do histórico |
| `--fonte-marca` | 2,25rem | Título do site |

**Espaçamento:** escala `--esp-1` a `--esp-7` = 4, 8, 12, 16, 24, 32, 48 px.
**Raios:** `--raio-rolo` 12 px (cartões), `--raio-botao` 10 px. **Larguras:**
coluna `--largura-max` 30rem (480 px); máquina e "Jogar" `--largura-maquina`
27rem.
**Sombras:** `--sombra-cartao` (cartões, `0 10px 28px` preto a 28%) e
`--sombra-cilindro` (degradê escuro em cima e embaixo de cada janela).
**Outras:** `--tamanho-medalha` 2,75rem, `--alvo-minimo` 48 px, `--borda-foco`
3 px.

## 3. Componentes

Implementados em `public/css/estilo.css`. Os símbolos são SVGs em
`public/img/simbolos/`, desenhados no estilo do princípio 10, com cores
próprias dentro do SVG; `public/img/estrela.svg` e `public/img/sem-trio.svg`
completam os ícones. O gabinete é `public/img/maquina.svg`. Favicon:
`simbolos/trevo.svg`.

| Componente | Regras |
|---|---|
| **Gabinete** | `img/maquina.svg` (372 × 292): corpo dourado, base. Largura da coluna até `--largura-maquina`, proporção fixa. O que vai por cima é posicionado em porcentagens dessas medidas, para encolher e crescer junto. Oculto para leitor de tela |
| **Rolo** | 3 janelas lado a lado, centralizadas no gabinete (e na página), fundo `--cor-fundo`, com `--sombra-cilindro` por cima (curva do cilindro). Cada uma recorta uma fita vertical: o símbolo da linha no meio, os vizinhos aparecendo pela metade em cima e embaixo |
| **Placa** | Uma por rolo, na base do gabinete, com o nome do símbolo, inicial maiúscula (fonte pequena, cores de placa) |
| **Alavanca** | Feita em CSS, à direita do gabinete: haste de metal e bola vermelha. Só enfeite, não é clicável |
| **Estrela** | `img/estrela.svg` sobreposta ao topo do gabinete, sem empurrar o layout |
| **Botão primário** (`.botao-primario`: "Continuar" e "Jogar") | "Continuar": altura mínima 48 px, fundo primário, texto branco. "Jogar": vermelho em degradê com base escura, 3,5rem de altura, fonte de resultado, largura da máquina. Desativado (cores de desativado e `disabled`) do clique até o fim da animação |
| **Foco** | Contorno azul de 3 px mais um anel claro em volta, para aparecer no fundo escuro |
| **Botão de texto** ("Trocar") | Texto na cor primária, sublinhado, sem fundo nem borda, altura mínima 48 px. Desativado durante a jogada: texto suave, sem sublinhado |
| **Botão de som** (`.botao-som`) | Só o desenho, 48 × 48 px, sem fundo nem borda, à esquerda de "Trocar". Ligado: alto-falante com ondas, na cor primária (`img/som-ligado.svg`); desligado: com um X, no texto suave (`img/som-desligado.svg`). Nome "Som" e `aria-pressed` para leitor de tela. Funciona também durante a jogada |
| **Cartão** | Fundo superfície, borda decorativa, raio do rolo, `--sombra-cartao`: identificação, barra "Jogando como", resultado e histórico |
| **Cartão de identificação** | Campo de apelido, mensagem de erro, aviso de privacidade e "Continuar" |
| **Contador** | Sobre a página, em texto claro: rótulo "Jogadas fora do histórico" e a quantidade em fonte de resultado. Escondido até a primeira tentativa do dia terminar (4.2) |
| **Pop-up** (`.pop-up`) | `<dialog>` com borda dourada, título em fonte de título, texto e um botão primário na largura toda. Usado na passagem para a segunda etapa e no aviso do histórico |
| **Medalha** | Círculo de `--tamanho-medalha` com um desenho a 66%, borda de 2 px. Em grupo, uma fica um pouco sobre a outra |
| **Botão secundário** ("Qual era a minha chance em cada etapa?") | Texto na cor primária, borda primária, fundo transparente, altura mínima 48 px. Abre e fecha o detalhe (`aria-expanded`) |
| **Campo de apelido** | Rótulo visível "Seu nome ou apelido", fonte 16 px, borda do campo, altura mínima 48 px, `maxlength` 20 |
| **Cartão de resultado** | As três linhas da 7.5 do código. A primeira em `--fonte-titulos`, fonte de título e negrito |
| **Item do histórico** | Medalha(s) à esquerda; frase com o apelido em negrito e, embaixo, o tempo em fonte pequena e texto suave. Trio: fundo de sorte e borda primária nas medalhas. Raríssima: fundo ouro e borda ouro nas medalhas. "Sem sorte": texto suave, sem fundo |
| **Item do FAQ** (`.faq__item`) | `<details>` nativo (teclado e leitor de tela sem JS): pergunta na cor primária e negrito, altura mínima 48 px, linha decorativa entre os itens; a resposta abre embaixo |
| **Aviso** | Fundo e texto de aviso, raio do botão, fonte pequena |
| **Rodapé** (`.rodape`) | Nas duas páginas: "Feito com ♥ por André Mayer - Versão: X", fonte pequena, centralizado, com dois links (`.link-pagina`): "Feito com ♥ por André Mayer" abre o GitHub do usuário em outra aba, para não perder a jogada, e "Versão: X" abre a 4.8. Fica no fim da janela mesmo com pouco conteúdo (`body` em flex e `.pagina` com `flex: 1`). O coração é `img/coracao.svg`, com `alt="amor"` |
| **Link sobre a página** (`.link-pagina`) | Link direto no fundo verde: branco, sublinhado, com espaço em cima e embaixo para passar de 48 px de altura |
| **Mensagem de erro** | Texto na cor de erro, logo abaixo do elemento a que se refere, com `role="alert"`. O erro geral, sobre a página, tem fundo superfície |

## 4. O desenho de cada entrega

### 4.1 Página do jogo

Uma só coluna, centralizada, sobre o fundo verde-escuro, com o título
"Jogue e teste a sua sorte" no topo (`--fonte-titulos`, `--cor-titulo`) e dois passos. Recarregar a
página volta ao passo 1.

**Passo 1, identificação:** cartão com o campo de apelido, o aviso de
privacidade (literal na 7.9 do código) e o botão "Continuar" (Enter também
continua). A máquina fica escondida. Ao continuar, o servidor confere o
apelido (o botão fica desativado enquanto isso) e pede o captcha (4.5), que
aparece logo abaixo do cartão, que continua na tela. Confirmado, a máquina
aparece sozinha, e o foco vai para "Jogar".

**Passo 2, jogo,** de cima para baixo:

1. Barra "Jogando como X", com o botão de som (4.2) e o botão de texto
   "Trocar" (volta ao passo 1; desativado durante a jogada).
2. Captcha no jogo, só quando o servidor pede (4.5).
3. Máquina: gabinete com os 3 rolos, as placas na base e a alavanca à
   direita; a estrela, só na raríssima, sobreposta ao topo.
4. Botão "Jogar", logo abaixo da máquina e com a mesma largura.
5. Contador, abaixo do botão, só depois da primeira tentativa do dia (4.2).
6. Linha da etapa, abaixo do contador (4.2).

**Abaixo dos passos:** a área do resultado (cartão, botão de detalhe, aviso de
limite), o histórico do dia e as perguntas frequentes (4.7), estes dois
visíveis nos dois passos. Por último, o rodapé (seção 3).

### 4.2 Máquina e animação

- **Cada clique em "Jogar" gira uma etapa.** Sem trio na primeira, sai o
  resultado. Com trio, 0,8 s depois abre o pop-up da segunda etapa, e ela só
  gira com um novo clique em "Jogar".
- **Pop-up da segunda etapa** (`<dialog>`, `.pop-up`): borda dourada, as 3
  medalhas do trio, o aviso (literal na 7.5 do código) e um botão
  "Continuar", que **só fecha** o aviso (Esc também). O foco vai para o "Jogar"
  da máquina, o único que gira a segunda. Surge em 0,4 s (sem animação com
  movimento reduzido) e não tem confete, que é dos resultados (4.3). Até a
  segunda terminar, "Trocar" fica desativado e o histórico, congelado.
- **Contador:** "Jogadas fora do histórico", escondido antes da primeira
  tentativa do dia. Com trio nela, aparece em 0 junto com o resultado, no fim
  da segunda etapa; sem trio, só no "OK" do aviso do histórico. Depois sobe 1
  quando o servidor aceita cada tentativa, sem total, porque a pessoa pode
  continuar jogando. Na virada do dia some de novo (verificado a cada 10 s,
  menos com jogada, segunda etapa ou aviso em aberto).
- **Aviso do histórico** (pop-up): só na primeira tentativa do dia sem trio, 0,8 s
  depois do resultado. Texto literal na 7.8 do código. "OK" (Esc também) fecha,
  mostra o contador e leva o foco ao "Jogar"; não gira a máquina.
- **Linha da etapa,** abaixo do contador, centralizada (no celular, equilibrada
  em duas linhas), o único lugar que fala da etapa. Vazia,
  ela some e não ocupa espaço: parada, "A segunda etapa só acontece se
  sair um trio na primeira."; na 1ª etapa, vazia, e assim fica se não sair
  trio; com trio, "Saiu na primeira etapa:" com os 3 desenhos e
  nomes. Não há rótulo para nenhuma das etapas.
- Antes da primeira jogada, os rolos mostram tucano, guaraná e onça, com as
  placas vazias, só de enfeite.
- Cada rolo é uma janela sobre uma fita vertical que desce. Os vizinhos que
  aparecem em cima e embaixo são só o desenho do cilindro: `montarJanelas`
  (`public/js/animacao.js`) os escolhe para que nenhuma diagonal nem as linhas
  de cima e de baixo formem um trio. Não voltar à ordem fixa da etapa: ela
  formava trios na diagonal, que pareciam prêmio ou "quase" (invariante 5 do
  código).
- As placas com os nomes são lidas por leitor de tela; rolos e alavanca, não.
- A alavanca desce e volta uma vez (0,7 s) no clique em "Jogar".
- Os rolos começam juntos e param um de cada vez, da esquerda para a direita.
  Valores provisórios: param em 0,9 s, 1,4 s e 1,9 s; a etapa 2
  é igual. O resultado sai na última parada.
- Com `prefers-reduced-motion`: sem giro e sem alavanca; cada rolo mostra
  direto o símbolo, em 0,4 s, 0,8 s e 1,2 s, para manter a ordem.
- O giro começa só depois da resposta do servidor; não há giro de espera.
- Durante o giro passam todos os símbolos da etapa, e o resultado só se fixa
  na janela na parada. Não voltar a girar só com os símbolos sorteados:
  entregava o trio antes da parada.
- O nome aparece na placa quando o rolo para; durante o giro ela fica vazia.
- **Som,** gerado pelo navegador, sem arquivo de áudio. As músicas estão em
  `public/js/musicas.js`; `GIRO` e `VITORIA`, no topo, escolhem qual toca:
  - Giro `classico`: caixinha alegre, melodia e baixo. Guardada, sem uso:
    `arcade`, de 8 bits, com arpejo e bateria.
  - O giro toca igual em toda jogada e nas duas etapas, cortado na última
    parada, com o mesmo efeito na parada de cada rolo. Não fazer nada disso
    mudar conforme o que saiu: criaria expectativa.
  - Vitória `fanfarra`: só com trio, depois da última parada. Curta (1,3 s) na
    primeira etapa; longa (3,1 s) na segunda. `classica`: a anterior, guardada.
    Sem trio, silêncio: nada de som de derrota.
  - Uma música por vez: um novo giro corta a comemoração.
  - Ligado de início; o botão da barra desliga e liga na hora, e o navegador
    lembra a escolha. Com movimento reduzido, o som continua.
- Onde: `public/js/animacao.js`; a pausa antes dos dois pop-ups, em `public/js/app.js`.

### 4.3 Resultado e efeitos

Textos: seções 7.5 e 7.6 do `CONTEXTO_CODIGO.md`.

| Categoria | Efeito |
|---|---|
| Sorte raríssima | Janelas douradas (`--cor-ouro-janela`) com contorno claro, estrela em SVG sobre o topo da máquina e confetes. **Exclusivo dela** (o gabinete é dourado sempre). Comemoração sonora longa (4.2) |
| Muita sorte | Confetes e comemoração sonora longa |
| Com sorte | Cartão de resultado com fundo de sorte e borda primária |
| Sem sorte | Nenhum efeito |

- "Muita sorte" não destaca o cartão.
- Confetes: feitos à mão, sem biblioteca; 60, em 4 cores (seção 2), caem uma
  vez só (queda de 2,5 s) e somem em 3,5 s. Com movimento reduzido, não
  aparecem; a estrela fica parada.
- O detalhe por etapa abre logo abaixo do cartão, com as duas linhas.

### 4.4 Histórico

- Cartão com topo em degradê verde (primária escura → primária): título
  "Últimos resultados", data por extenso (horário de Brasília) e 3 medalhas de enfeite
  (tucano, onça e arara).
- Cada item (seção 3): à esquerda, uma medalha com o símbolo de cada trio
  (sem trio: `img/sem-trio.svg`; raríssima: também a medalha de estrela); ao
  lado, a frase com o apelido em negrito e o tempo embaixo.
- Item novo entra com animação de 0,5 s; não na primeira carga nem com
  movimento reduzido.
- Sem numeração, para não parecer ranking (invariante 6 do código).
- Atualiza a cada 10 s só com a aba visível (`visibilitychange`), e fica
  congelado durante a animação de quem está jogando.
- "há X min" é recalculado a cada atualização, pelo relógio do servidor.
  Abaixo de 1 min: "agora"; a partir de 60 min: "há N h".
- A própria tentativa entra na hora no histórico de quem jogou (a CDN pode
  demorar até 10 s para entregar a versão nova).
- Lista vazia: "O histórico de hoje ainda está vazio."

### 4.5 Avisos e erros

- Aviso de limite (literal na 7.8 do código): no cartão de resultado,
  sempre.
- Apelido inválido (conferido na tela ou recusado pelo servidor) ou bloqueado
  pelo filtro de palavrões (só o servidor confere, ao clicar em "Continuar" e de novo
  ao jogar), ou sem resposta do servidor: volta ou fica no passo 1, com a mensagem de erro abaixo do campo, que recebe o foco.
- Captcha: só quando o servidor pede, com a mensagem em estilo de aviso. O mesmo
  bloco serve aos dois passos (`pedirCaptcha` em `public/js/app.js` o move): na
  entrada, abaixo do cartão do apelido; no jogo, entre a barra "Jogando como" e
  a máquina.
  - Modo turnstile: o widget da Cloudflare aparece sob a mensagem, em
    português, tema claro, largura total (compacto abaixo de 300 px).
    Confirmado, a entrada ou a jogada segue sozinha. Se falhar, o widget some e
    aparece `Não foi possível confirmar que você não é um robô. Clique em "Jogar" para tentar de novo.`
    como erro geral; na entrada, a mensagem sai no campo do apelido, com
    `Clique em "Continuar"` no lugar de `Clique em "Jogar"`.
  - Modo local, só no PC: botão secundário "Confirmar (modo local)".
- Bloqueio por IP e falha do servidor: mensagem de erro no lugar do cartão de
  resultado, sem rolos girando.
- Sem conexão: `Não foi possível falar com o servidor.` (`public/js/api.js`).

### 4.6 Receita para uma entrega nova

1. Leia os princípios (seção 1) e as decisões do usuário (seção 7).
2. Use só as variáveis da seção 2; se faltar uma, crie uma variável nova e
   registre-a lá.
3. Monte com os componentes da seção 3; componente novo também é registrado
   na seção 3.
4. Confira o contraste (princípio 4), o teclado (5), o movimento reduzido (6)
   e a tela de 360 px (1).
5. Registre o desenho numa subseção nova da seção 4.

### 4.7 Perguntas frequentes

- Último bloco antes do rodapé, depois do histórico: cartão branco com o título
  "Perguntas frequentes" e 7 itens (seção 3), todos fechados ao abrir a página.
  O topo colorido fica só no histórico, que é o destaque.
- Texto fixo em `public/index.html`; `tests/test_tela.py` confere os números
  e as categorias com os do servidor.
- As categorias são explicadas pela condição, sem a chance de cada uma, para
  não compará-las. A chance citada é a de formar trio em cada etapa.

### 4.8 Página de versões

- `public/versoes.html`, sem JS, com o mesmo fundo e a mesma coluna do jogo.
  Chega-se pelo número da versão no rodapé.
- De cima para baixo: título "Versões do jogo"; um cartão com a lista da mais
  nova para a mais antiga (número na cor primária e uma frase, separados por
  linha decorativa); o link "Voltar ao jogo"; o mesmo rodapé.
- O que escrever em cada versão: 7.12 do `CONTEXTO_CODIGO.md`.
- O link da versão funciona também durante a jogada. Consequência aceita: sair
  por ele equivale a recarregar a página (invariante 19 do código); a tentativa
  já está contada, e a volta cai no passo 1.

### 4.9 Divulgação (Instagram)

- Imagens em `docs/stories-instagram/` (só no PC). Fonte: `fonte/stories.html`;
  `fonte/gerar.ps1` gera os PNGs com o Chrome.
- **5 stories de 1080 × 1920, postados em sequência:** apresentação, como funciona,
  chances, resultados e convite com a caixa do link. Só o último chama para jogar.
- **Fundos claros e foscos** (creme, azul, pêssego) e desenho plano. Na apresentação,
  a árvore de possibilidades da primeira etapa: 27 resultados, com os 3 trios em
  verde. No card das chances, cada pessoa é um resultado possível, e as que seguram
  um troféu são os trios: 27 com 3 e 125 com 5, uma por linha.
- **Fora:** dourado, máquina, alavanca, botão brilhante, raios, bolas de sorteio e
  verde-escuro de mesa de jogo.
- O card das chances mostra 3 × 3 × 3 e 5 × 5 × 5; no site, multiplicações seguem
  proibidas (7.4 do código).
- Texto só entre 250 e 1650 px de altura: o Instagram cobre o topo e a base.
- Letra: Bricolage Grotesque (licença OFL, em `fonte/`), só na divulgação; o site
  continua com as fontes do sistema (seção 2).
- Mesmas regras de texto do site: sem expectativa, sem "quase", sem citar captcha
  nem limite de tentativas.
- Artes anteriores, cada uma com a sua fonte: `versao-1/` (recusada) e `versao-2/`
  (máquina dourada, "Você está com sorte hoje?", Mega da Virada e card das 27
  jogadas).

## 5. Interface

- Duas páginas, a do jogo (4.1) e a de versões (4.8), sem menu; a ligação é o
  link do rodapé.
- Só tema claro por enquanto (tema escuro: pendência, sem decisão).
- Idioma pt-BR (`<html lang="pt-BR">`).

## 6. Armadilhas visuais já descobertas

(nada registrado ainda)

## 7. Decisões vigentes do usuário

O que não está aqui foi decidido pelo Claude, é provisório e pode ser
ajustado pelo usuário sem conflito.

### 7.1 Todas as telas

- **Acesso pela web, com muito mais acesso de celular do que de computador**:
  o desenho parte do celular (26/12/2026). → 1.
- **Visual profissional, não "padrão": a máquina simula o caça-níquel dourado
  do esboço do usuário** (gabinete dourado, 3 rolos cilíndricos com os
  vizinhos aparecendo em cima e embaixo, base e alavanca de bola vermelha).
  Substitui, só na aparência, o antigo "visual simplista"; não voltar à
  interface lisa (26/12/2026). → 3, 4.2.
- **Sem cara de jogo viciante:** sem luz piscando e sem convite para jogar de
  novo (26/12/2026). → 1.
- **Interface limpa e responsiva**, com símbolos em SVG fáceis de trocar; sem
  emojis, som novo ou identidade visual definitiva sem consulta (26/12/2026). → 1.
- **Todo texto de chance diz de que é a chance, e ela é a de ganhar**, mesmo
  para quem perdeu; não voltar à chance de não formar trio (26/12/2026). → 4.3.
- **O guaraná não tem a semente que parecia um olho**; não voltar a ela
  (26/12/2026). → 3.
- **O restante do layout fica a critério do Claude**; o usuário ajusta depois
  (26/12/2026).
- **Ícones vetoriais bem desenhados.** Os provisórios geométricos foram
  recusados: não voltar a eles (26/12/2026). → 1, 3.
- **O título no topo da página é "Jogue e teste a sua sorte"**; não voltar a
  "Minha Sorte" ali. A aba do navegador continua com o nome do projeto
  (27/12/2026). → 4.1.
- **Rodapé "Feito com ♥ por André Mayer - Versão: X",** com o coração vermelho
  em ícone. "Feito com…" leva ao GitHub do usuário, e a versão, à página de
  versões (27/12/2026). → 3.
- **Uma página mostra, resumido, o que entrou em cada versão** (27/12/2026).
  → 4.8.

### 7.2 Máquina

- **Os 3 rolos centralizados, com o botão "Jogar" logo abaixo deles**
  (26/12/2026). → 4.1, 3.
- **Identificar-se com o apelido vem antes de rolar a roleta**; a máquina só
  aparece depois (26/12/2026). → 4.1.
- **O apelido é conferido ao clicar em "Continuar"**; recusado, a máquina nem
  aparece (27/12/2026). → 4.1, 4.5.
- **O primeiro captcha vem logo depois do apelido e do "Continuar"**, antes de a
  máquina aparecer (27/12/2026). → 4.1, 4.5.
- **Depois da entrada, o captcha volta a cada 20 jogadas** daquele aparelho, não
  as da rede (regra na 7.8 do código); não voltar a 10 (27/12/2026). → 4.5.
- **Um lugar só fala da etapa:** repetir "Etapa 1" e "Etapa 2" na tela era
  redundante; não voltar a isso (26/12/2026). → 4.2.
- **Um clique em "Jogar" por etapa:** a primeira dá o resultado; com trio, um
  aviso de parabéns diz que a pessoa passou para a segunda, a "prova real", e
  ela clica em "Jogar" de novo (26/12/2026). → 4.2.
- **O aviso de parabéns nunca aciona a roleta:** ele só fecha; quem gira é o
  "Jogar" da máquina (26/12/2026). → 4.2.
- **Sem o texto "Primeira etapa" no topo da máquina;** não voltar a ele
  (26/12/2026). → 4.2.
- **A primeira tentativa do dia não entra no contador,** que só aparece depois
  dela, conta as seguintes a partir do 0 e conta tentativas, não cliques. Sem
  "Tentativas de hoje": não voltar a ele (27/12/2026). → 4.2.
- **Quem não ganha na primeira tentativa do dia recebe um aviso** de que as
  próximas não aparecem no histórico, e o contador só aparece depois do "OK"
  (27/12/2026). → 4.2.
- **O contador tem um nome que se explica, "Jogadas fora do histórico";** não
  voltar a "Jogadas extras de hoje" (27/12/2026). → 4.2.
- **A quantidade de tentativas fica abaixo do botão "Jogar"** (26/12/2026).
  → 4.1.
- **Uma tentativa na primeira etapa; a segunda, também única, só para quem
  forma trio na primeira** (26/12/2026). → 4.2.
- **"Saiu na primeira etapa" fica abaixo de "Jogadas fora do histórico";** não
  voltar ao topo da máquina (27/12/2026). → 4.1, 4.2.
- **O nome do símbolo que saiu começa com maiúscula** ("Trevo", "Tucano"), nas
  placas e na linha da etapa; dentro de frase, o plural segue minúsculo
  (27/12/2026). → 3, 4.2.
- **Sem espaço vazio abaixo de "Jogadas fora do histórico"**, nem com o resultado
  na tela nem durante o giro; não voltar a reservar altura ali (27/12/2026). → 4.2.
- **Música de caça-níquel no giro e comemoração quando sai trio**, ligadas de
  início, com um botão que desliga e lembra a escolha; não voltar ao jogo sem
  som (27/12/2026). → 4.2, 3.
- **O giro toca a primeira música** (`classico`), escolhida depois de comparar
  com uma mais arcade (27/12/2026). → 4.2.
- **Quem forma trio ouve um som de vitória de verdade,** uma fanfarra
  (27/12/2026). → 4.2.

### 7.3 Histórico

- **Aparece a primeira tentativa do dia de cada pessoa, ganhando ou não**; as
  outras tentativas são livres e não entram (26/12/2026). → 4.4.
- **O título do histórico diz o que a lista mostra**; não voltar a "Hoje",
  que não explicava nada (26/12/2026). → 4.4.
- **O bloco do histórico precisa de destaque visual**; não voltar à lista simples
  (26/12/2026). → 4.4, 3.

### 7.4 Perguntas frequentes

- **Depois dos últimos resultados há um FAQ** que explica como o jogo funciona
  (27/12/2026). → 4.7.
- **O FAQ não informa o limite de tentativas nem quando o captcha aparece**,
  para não ajudar quem tentar burlar; não voltar a citá-los (27/12/2026).
  → 4.7.

### 7.5 Divulgação

- **Caixa vazia no lugar do endereço do site**, onde o usuário cola a figurinha de
  link do Instagram; não escrever o endereço ali (27/12/2026). → 4.9.
- **Não pode parecer chamada de casa de apostas ("tigrinho").** O usuário gostou das
  artes da `versao-2`, mas elas passavam essa impressão: não voltar àquele visual na
  divulgação (27/12/2026). → 4.9.
- **Sequência definida pelo usuário:** apresentação, como funciona, categorias e
  convite, com o card das chances no meio (27/12/2026). → 4.9.
- **O primeiro card só apresenta:** "E se você pudesse testar a sua sorte com a
  matemática antes de fazer uma aposta? Agora é possível!", sem botão nem convite para
  o site; termina chamando para os próximos stories. Visual profissional: não voltar
  ao trevo enorme sobre o campo de trevos, nem ao nome "Minha Sorte" no topo
  (27/12/2026). → 4.9.
- **O card "Como funciona?" usa o texto do usuário:** apelido; "Jogar" gira os
  rolos, e 3 iguais levam à segunda etapa; esta é a "prova real", com 5 símbolos em vez
  de 3. Dizer "rolos", não "roleta", que lembra cassino (27/12/2026). → 4.9.
- **O card da matemática é didático, para celular,** e mostra a chance real de ganhar
  na primeira e na segunda etapa, com **pessoas, e as que ganharam com um troféu na
  mão**; não voltar aos trevos. Termina com a chance de trio nas duas ("Haja sorte!")
  (27/12/2026). → 4.9.
- **Frase do convite: "Toque e jogue por diversão"** (27/12/2026). → 4.9.

## 8. Como manter este arquivo

- Memória do design vigente, não histórico; edite no lugar e troque a data
  "Atualizado em".
- **Todo pedido de layout do usuário vira um item da seção 7**, na subseção
  da tela, com a data no fim. Pedido que contradiz um item anterior o
  substitui; se a troca for contraintuitiva, acrescente "não voltar a X".
- Antes de qualquer ajuste visual, confira a seção 7; se o pedido desfaz uma
  decisão anterior, avise o usuário antes de mudar.
- Números de seção e de princípio não mudam; item que deixou de valer vira
  `N. (retirado: motivo)`.

| Mudou… | Seção |
|---|---|
| Princípio que vale para tudo | 1 |
| Cor, fonte | 2 |
| Componente | 3 |
| Desenho de uma tela ou saída | 4.x da entrega |
| Navegação, tema, padrão de tela | 5 |
| Armadilha visual | 6 |
| Pedido de layout do usuário | 7 (sempre) |

Se a mudança também tocou regra, arquivo ou arquitetura, atualize o
`CONTEXTO_CODIGO.md` (regras na seção 12 dele).
