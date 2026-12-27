// Só animação: recebe o resultado pronto e o mostra (princípio 8 do CONTEXTO_DESIGN.md).
// Nada aqui decide resultado; Math.random só espalha os confetes.

import { criarImagemDoSimbolo } from "./imagens.js";

const PARADAS_MS = [900, 1400, 1900]; // cada rolo para num momento (4.2)
const PARADAS_REDUZIDO_MS = [400, 800, 1200]; // sem giro: um símbolo a cada 0,4 s
const SIMBOLOS_POR_SEGUNDO = 12; // velocidade média da fita
const CORES_CONFETE = 4;
const QUANTIDADE_CONFETES = 60;

function movimentoReduzido() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function esperar(ms) {
  return new Promise((resolver) => setTimeout(resolver, ms));
}

// Cada rolo é uma janela sobre uma fita vertical de símbolos. A posição 1 da
// fita fica no centro da janela; a 0 e a 2 aparecem pela metade, em cima e
// embaixo. `rolos` é uma lista de { fita, placa }: a placa mostra o nome.
function criarCelula(id) {
  const imagem = criarImagemDoSimbolo(id);
  imagem.className = "rolo__imagem";
  return imagem;
}

function montarFita(fita, ids) {
  fita.replaceChildren(...ids.map(criarCelula));
}

// Os 3 símbolos visíveis em cada rolo: [em cima, centro, embaixo]. `centros` é
// o resultado; os vizinhos são só o desenho do cilindro, escolhidos para que
// nenhuma diagonal nem as linhas de cima e de baixo formem um trio, que
// pareceria prêmio ou "quase" (invariante 5). Exige 3 símbolos ou mais.
function montarJanelas(ids, centros) {
  const [c1, c2, c3] = centros;
  const fora = (...proibidos) => ids.filter((id) => !proibidos.includes(id));
  // Diagonais: os vizinhos do rolo 1 nunca repetem o centro do rolo 2.
  const v1 = fora(c1, c2);
  const cima = v1[0];
  const baixo = v1[v1.length - 1];
  // Linhas de cima e de baixo: o rolo 2 nunca repete o vizinho do rolo 1.
  const v3 = fora(c3);
  return [
    [cima, c1, baixo],
    [fora(c2, cima)[0], c2, fora(c2, baixo).at(-1)],
    [v3[0], c3, v3.at(-1)],
  ];
}

// Antes da primeira jogada: três símbolos diferentes, sem nome, só de enfeite.
export function mostrarRolosParados(rolos) {
  const ids = ["tucano", "guarana", "onca"];
  const janelas = montarJanelas(ids, ids);
  rolos.forEach(({ fita, placa }, i) => {
    montarFita(fita, janelas[i]);
    placa.textContent = "";
  });
}

// Gira os 3 rolos e para um de cada vez, da esquerda para a direita.
// Durante o giro passam TODOS os símbolos da etapa (`simbolosDaEtapa`): o
// resultado só entra na janela no fim. `aoParar` é chamada na parada de cada rolo.
export function animarJogada(rolos, jogada, simbolosDaEtapa, aoParar) {
  const reduzido = movimentoReduzido();
  const paradas = reduzido ? PARADAS_REDUZIDO_MS : PARADAS_MS;
  const ids = simbolosDaEtapa.map((s) => s.id);
  const n = ids.length;
  const janelas = montarJanelas(ids, jogada.map((s) => s.id));

  rolos.forEach(({ fita, placa }, i) => {
    placa.textContent = "";
    if (reduzido) {
      fita.replaceChildren();
      return;
    }
    // A fita desce: o resultado fica no começo dela e o que está na tela, no fim.
    const alvo = ids.indexOf(jogada[i].id);
    const passos = Math.round((paradas[i] / 1000) * SIMBOLOS_POR_SEGUNDO);
    const meio = Array.from({ length: passos }, (_, k) => ids[(alvo - 1 + k + n) % n]);
    meio.splice(0, 3, ...janelas[i]);
    const atuais = [...fita.children].map((c) => c.getAttribute("src").match(/(\w+)\.svg$/)[1]);
    montarFita(fita, [...meio, ...atuais]);
    fita.animate(
      [{ transform: `translateY(${-(passos + 1) * 100}%)` }, { transform: "translateY(-100%)" }],
      { duration: paradas[i], easing: "cubic-bezier(0.3, 0.1, 0.35, 1)", fill: "backwards" },
    );
  });

  return new Promise((resolver) => {
    rolos.forEach(({ fita, placa }, i) => {
      setTimeout(() => {
        montarFita(fita, janelas[i]);
        placa.textContent = jogada[i].nome;
        aoParar();
        if (i === rolos.length - 1) resolver();
      }, paradas[i]);
    });
  });
}

// A alavanca desce e volta uma vez, no clique em "Jogar". É só enfeite.
export function puxarAlavanca(alavanca) {
  if (movimentoReduzido()) return;
  const opcoes = { duration: 700, easing: "ease-in-out" };
  // A bola percorre 3 vezes a própria altura por unidade de escala da haste.
  const escala = -0.6;
  alavanca.querySelector(".alavanca__haste").animate(
    [{ transform: "scaleY(1)" }, { transform: `scaleY(${escala})`, offset: 0.45 }, { transform: "scaleY(1)" }],
    opcoes,
  );
  alavanca.querySelector(".alavanca__bola").animate(
    [
      { transform: "translateY(0)" },
      { transform: `translateY(${300 * (1 - escala)}%)`, offset: 0.45 },
      { transform: "translateY(0)" },
    ],
    opcoes,
  );
}

// Confetes caem uma vez e somem. Com movimento reduzido, não aparecem.
export function soltarConfetes(container) {
  if (movimentoReduzido()) return;
  for (let i = 0; i < QUANTIDADE_CONFETES; i += 1) {
    const confete = document.createElement("span");
    confete.className = `confete confete--${(i % CORES_CONFETE) + 1}`;
    confete.style.left = `${Math.random() * 100}%`;
    confete.style.animationDelay = `${Math.random() * 0.6}s`;
    container.appendChild(confete);
  }
  setTimeout(() => container.replaceChildren(), 3500);
}
