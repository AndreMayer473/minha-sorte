// Histórico do dia (CONTEXTO_DESIGN.md, 4.4).
// Atualiza a cada 10 s só com a aba visível, e fica parado enquanto a pessoa joga.
// As frases entram com textContent, nunca como HTML (invariante 12).

const INTERVALO_MS = 10_000;
const TAMANHO = 20;
const PENDENTE_POR_S = 60; // a CDN guarda o histórico por até 10 s

function tempoDecorrido(segundos) {
  if (segundos < 60) return "agora";
  const minutos = Math.floor(segundos / 60);
  if (minutos < 60) return `há ${minutos} min`;
  return `há ${Math.floor(minutos / 60)} h`;
}

// Desenho de cada trio. A API manda só a frase pronta, então o símbolo é
// reconhecido pelo plural (PLURAIS em simbolos.py; tests/test_tela.py confere).
const SIMBOLO_DO_PLURAL = {
  tucanos: "tucano",
  guaranás: "guarana",
  onças: "onca",
  araras: "arara",
  trevos: "trevo",
};

// O apelido não pode ter aspas: o que vem depois da última é texto do servidor.
function simbolosDosTrios(frase) {
  const fim = frase.slice(frase.lastIndexOf('"') + 1);
  return [...fim.matchAll(/3 (\p{L}+)/gu)].map((m) => SIMBOLO_DO_PLURAL[m[1]]).filter(Boolean);
}

function criarMedalha(src) {
  const medalha = document.createElement("span");
  medalha.className = "medalha";
  const imagem = document.createElement("img");
  imagem.src = src;
  imagem.alt = "";
  medalha.append(imagem);
  return medalha;
}

function criarMedalhas(item) {
  const grupo = document.createElement("span");
  grupo.className = "item-historico__medalhas";
  const simbolos = simbolosDosTrios(item.frase);
  const imagens = simbolos.map((id) => `/img/simbolos/${id}.svg`);
  if (item.resultado === "sorte_rarissima") imagens.push("/img/estrela.svg");
  if (imagens.length === 0) imagens.push("/img/sem-trio.svg");
  grupo.append(...imagens.map(criarMedalha));
  return grupo;
}

// A frase inteira, com o apelido em negrito.
function criarFrase(frase) {
  const elemento = document.createElement("span");
  const partes = frase.match(/^(.+)( (?:está|tirou) ".*)$/);
  if (!partes) {
    elemento.textContent = frase;
    return elemento;
  }
  const nome = document.createElement("strong");
  nome.textContent = partes[1];
  elemento.append(nome, partes[2]);
  return elemento;
}

function dataPorExtenso(epoch) {
  const texto = new Intl.DateTimeFormat("pt-BR", {
    timeZone: "America/Sao_Paulo",
    weekday: "long",
    day: "numeric",
    month: "long",
  }).format(new Date(epoch * 1000));
  return texto.charAt(0).toUpperCase() + texto.slice(1);
}

const chave = (item) => `${item.momento}|${item.frase}`;
const mesmoItem = (a, b) => a.frase === b.frase && a.momento === b.momento;

export function criarHistorico({ lista, vazio, data, buscar }) {
  let itens = [];
  let pendentes = []; // a própria tentativa, até a CDN entregar a versão nova
  let agoraServidor = Date.now() / 1000;
  let recebidoEm = Date.now();
  let pausado = false;
  let jaDesenhados = null; // só item novo entra com animação; a 1ª lista, não

  function desenhar() {
    const agora = agoraServidor + (Date.now() - recebidoEm) / 1000;
    pendentes = pendentes.filter(
      (p) => agora - p.momento < PENDENTE_POR_S && !itens.some((i) => mesmoItem(i, p)),
    );
    const todos = [...pendentes, ...itens]
      .sort((a, b) => b.momento - a.momento)
      .slice(0, TAMANHO);

    const elementos = todos.map((item) => {
      const li = document.createElement("li");
      li.className = "item-historico";
      if (item.resultado === "sem_sorte") li.classList.add("item-historico--sem-sorte");
      if (item.resultado === "sorte_rarissima") li.classList.add("item-historico--rarissima");
      if (jaDesenhados && !jaDesenhados.has(chave(item))) li.classList.add("item-historico--novo");
      const texto = document.createElement("div");
      texto.className = "item-historico__texto";
      const tempo = document.createElement("span");
      tempo.className = "item-historico__tempo";
      tempo.textContent = tempoDecorrido(Math.max(0, agora - item.momento));
      texto.append(criarFrase(item.frase), tempo);
      li.append(criarMedalhas(item), texto);
      return li;
    });
    lista.replaceChildren(...elementos);
    jaDesenhados = new Set(todos.map(chave));
    vazio.hidden = todos.length > 0;
    data.textContent = dataPorExtenso(agora);
  }

  async function atualizar() {
    if (pausado || document.visibilityState !== "visible") return;
    try {
      const dados = await buscar();
      if (pausado) return; // começou uma jogada enquanto buscava
      itens = dados.itens;
      agoraServidor = dados.agora;
      recebidoEm = Date.now();
      desenhar();
    } catch {
      // sem conexão: mantém o que já está na tela e tenta no próximo ciclo
    }
  }

  return {
    iniciar() {
      atualizar();
      setInterval(atualizar, INTERVALO_MS);
      document.addEventListener("visibilitychange", atualizar);
    },
    pausar() {
      pausado = true;
    },
    retomar() {
      pausado = false;
      desenhar();
    },
    adicionarLocal(item) {
      pendentes.push(item);
    },
  };
}
