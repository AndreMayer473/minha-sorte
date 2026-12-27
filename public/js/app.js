// Lógica da tela: identifica a pessoa, pede a tentativa, espera a animação e
// mostra o resultado. Cada clique em "Jogar" gira uma etapa: a primeira e, só
// se sair trio nela, a segunda. O servidor já mandou as duas (invariante 19):
// o segundo clique só mostra a que estava guardada em `pendente`.
// A animação mora em animacao.js; aqui não se decide nada sobre o resultado.

import { MENSAGEM_SEM_CONEXAO, buscarHistorico, conferirApelido, jogar } from "./api.js";
import { animarJogada, esperar, mostrarRolosParados, puxarAlavanca, soltarConfetes } from "./animacao.js";
import { criarCaptcha } from "./captcha.js";
import { criarContador } from "./contador.js";
import { criarHistorico } from "./historico.js";
import { MENSAGEM_APELIDO_INVALIDO, validarApelido } from "./identificacao.js";
import { criarImagemDoSimbolo, criarMedalha } from "./imagens.js";
import { criarSom } from "./som.js";

const PAUSA_ANTES_DO_AVISO_MS = 800; // tempo de ver o que saiu antes de abrir um pop-up
const INTERVALO_CONTADOR_MS = 10_000;
const TEXTO_ANTES_DE_JOGAR = "A segunda etapa só acontece se sair um trio na primeira.";
const mensagemCaptchaFalhou = (botao) =>
  `Não foi possível confirmar que você não é um robô. Clique em "${botao}" para tentar de novo.`;
const TEXTO_RESUMO_ETAPA1 = "Saiu na primeira etapa:";

const $ = (id) => document.getElementById(id);
const el = {
  identificacao: $("identificacao"),
  apelido: $("apelido"),
  continuar: $("continuar"),
  erroApelido: $("erro-apelido"),
  jogo: $("jogo"),
  jogadorNome: $("jogador-nome"),
  trocar: $("trocar"),
  som: $("som"),
  captcha: $("captcha"),
  captchaMensagem: $("captcha-mensagem"),
  captchaConfirmar: $("captcha-confirmar"),
  maquina: $("maquina"),
  etapa: $("etapa"),
  etapaTexto: $("etapa-texto"),
  etapaSimbolos: $("etapa-simbolos"),
  estrela: $("estrela"),
  rolos: [...document.querySelectorAll(".rolo__fita")].map((fita, i) => ({
    fita,
    placa: document.querySelectorAll(".placa")[i],
  })),
  alavanca: $("alavanca"),
  jogar: $("jogar"),
  cartao: $("cartao"),
  linhas: [$("linha1"), $("linha2"), $("linha3")],
  botaoDetalhe: $("botao-detalhe"),
  detalhe: $("detalhe"),
  detalhes: [$("detalhe1"), $("detalhe2")],
  avisosLimite: [$("aviso-limite1"), $("aviso-limite2")],
  erroGeral: $("erro-geral"),
  passagem: $("passagem"),
  passagemSimbolos: $("passagem-simbolos"),
  passagemLinhas: [$("passagem1"), $("passagem2")],
  passagemContinuar: $("passagem-continuar"),
  avisoHistorico: $("aviso-historico"),
  avisoHistoricoOk: $("aviso-historico-ok"),
  confetes: $("confetes"),
};

const historico = criarHistorico({
  lista: $("lista-historico"),
  vazio: $("historico-vazio"),
  data: $("historico-data"),
  buscar: buscarHistorico,
});

const captcha = criarCaptcha($("captcha-widget"));
const contador = criarContador($("contador"), $("contador-texto"));
const som = criarSom();

let apelido = null; // definido na identificação
let jogando = false;
let pendente = null; // tentativa que espera o clique da segunda etapa

function preencher(elementos, textos) {
  elementos.forEach((elemento, i) => {
    elemento.textContent = textos[i];
  });
}

// Um lugar só fala da etapa: vazio enquanto a primeira gira; com trio, o que saiu.
function mostrarEtapa(texto, simbolos = []) {
  el.etapa.hidden = !texto; // vazia, não ocupa espaço
  el.etapaTexto.textContent = texto;
  el.etapaSimbolos.replaceChildren(
    ...simbolos.map((simbolo) => {
      const item = document.createElement("li");
      item.append(criarImagemDoSimbolo(simbolo.id), simbolo.nome);
      return item;
    }),
  );
  el.etapaSimbolos.hidden = simbolos.length === 0;
}

function irParaIdentificacao(erro) {
  limparTela();
  el.jogo.hidden = true;
  el.identificacao.hidden = false;
  el.erroApelido.textContent = erro || "";
  el.erroApelido.hidden = !erro;
  el.apelido.focus();
}

function irParaJogo() {
  limparTela();
  mostrarRolosParados(el.rolos);
  contador.atualizar();
  el.jogadorNome.textContent = apelido;
  el.identificacao.hidden = true;
  el.jogo.hidden = false;
  el.jogar.focus();
}

function limparTela() {
  el.erroApelido.hidden = true;
  el.erroGeral.hidden = true;
  esconderCaptcha();
  el.cartao.hidden = true;
  el.cartao.classList.remove("cartao--sorte");
  el.detalhe.hidden = true;
  el.botaoDetalhe.setAttribute("aria-expanded", "false");
  el.maquina.classList.remove("maquina--rarissima");
  el.estrela.hidden = true;
  mostrarEtapa(TEXTO_ANTES_DE_JOGAR);
}

function mostrarErroGeral(mensagem) {
  el.erroGeral.textContent = mensagem;
  el.erroGeral.hidden = false;
}

// O mesmo bloco serve aos dois passos: na entrada, abaixo do cartão do apelido;
// no jogo, acima da máquina. `antesDe` diz onde ele entra.
function pedirCaptcha(dados, { antesDe, aoConfirmar, aoFalhar }) {
  antesDe.before(el.captcha);
  el.captchaMensagem.textContent = dados.mensagem;
  el.captchaConfirmar.hidden = dados.modo_captcha !== "local";
  el.captchaConfirmar.onclick = () => aoConfirmar("local");
  el.captcha.hidden = false;
  if (dados.modo_captcha === "turnstile") {
    captcha.mostrar(dados.chave_site_captcha, { aoConfirmar, aoFalhar });
  }
}

function esconderCaptcha() {
  captcha.remover();
  el.captcha.hidden = true;
}

function falharCaptchaDaEntrada() {
  irParaIdentificacao(mensagemCaptchaFalhou("Continuar"));
}

function falharCaptchaDoJogo() {
  esconderCaptcha();
  mostrarErroGeral(mensagemCaptchaFalhou("Jogar"));
}

function mostrarBotaoDeSom() {
  el.som.setAttribute("aria-pressed", String(som.ligado()));
}

async function girar(jogada, simbolosDaEtapa) {
  som.comecarGiro();
  await animarJogada(el.rolos, jogada, simbolosDaEtapa, som.tocarParada);
  som.pararGiro();
}

async function girarPrimeira(dados) {
  mostrarEtapa("");
  await girar(dados.etapa1, dados.simbolos_da_etapa1);
  if (!dados.etapa2) return; // sem trio na primeira: a tentativa acaba aqui
  som.tocarVitoria();
  mostrarEtapa(TEXTO_RESUMO_ETAPA1, dados.etapa1);
  await esperar(PAUSA_ANTES_DO_AVISO_MS);
}

// O pop-up "você passou para a segunda etapa", com o trio que saiu.
function abrirPassagem(dados) {
  preencher(el.passagemLinhas, dados.textos.passagem);
  el.passagemSimbolos.replaceChildren(
    ...dados.etapa1.map((simbolo) => criarMedalha(criarImagemDoSimbolo(simbolo.id))),
  );
  el.passagem.showModal();
}

function mostrarResultado(dados) {
  preencher(el.linhas, dados.textos.resultado);
  preencher(el.detalhes, dados.textos.detalhe);
  preencher(el.avisosLimite, dados.textos.aviso_limite);

  // Efeitos (CONTEXTO_DESIGN.md, 4.3)
  if (dados.resultado === "sorte_rarissima") {
    el.maquina.classList.add("maquina--rarissima");
    el.estrela.hidden = false;
    soltarConfetes(el.confetes);
    som.tocarVitoria({ longa: true });
  } else if (dados.resultado === "muita_sorte") {
    soltarConfetes(el.confetes);
    som.tocarVitoria({ longa: true });
  } else if (dados.resultado === "com_sorte") {
    el.cartao.classList.add("cartao--sorte");
  }
  el.cartao.hidden = false;

  if (dados.item_historico) historico.adicionarLocal(dados.item_historico);
}

function travar() {
  jogando = true;
  el.jogar.disabled = true;
  el.trocar.disabled = true;
  historico.pausar(); // não revela o resultado no histórico antes da hora
}

function destravar() {
  jogando = false;
  el.jogar.disabled = false;
  // Falta a segunda etapa: "Trocar" e o histórico só voltam depois dela.
  if (pendente) return;
  el.trocar.disabled = false;
  // Botão desativado perde o foco: devolve, para jogar de novo pelo teclado (princípio 5).
  if (!el.jogo.hidden && document.activeElement === document.body) {
    el.jogar.focus({ preventScroll: true });
  }
  historico.retomar();
}

async function jogarSegunda() {
  if (jogando || !pendente) return;
  const dados = pendente;
  pendente = null;
  travar();
  som.preparar();
  puxarAlavanca(el.alavanca);
  try {
    await girar(dados.etapa2, dados.simbolos_da_etapa2);
    mostrarResultado(dados);
    contador.atualizar(); // com trio não há aviso: o contador aparece com o resultado
  } finally {
    destravar();
  }
}

async function tentar(tokenCaptcha) {
  if (jogando) return;
  travar();
  limparTela();
  som.preparar();
  puxarAlavanca(el.alavanca);

  try {
    const { ok, dados } = await jogar(apelido, tokenCaptcha);
    if (ok) {
      const primeiraDoDia = dados.numero_tentativa === 1;
      contador.registrar(dados.numero_tentativa);
      if (primeiraDoDia) contador.esconder(); // só aparece depois do resultado
      else contador.atualizar();
      await girarPrimeira(dados);
      if (dados.etapa2) {
        pendente = dados;
        abrirPassagem(dados);
      } else {
        mostrarResultado(dados);
        if (primeiraDoDia) {
          await esperar(PAUSA_ANTES_DO_AVISO_MS);
          el.avisoHistorico.showModal();
        }
      }
    } else if (dados.erro === "apelido_invalido" || dados.erro === "apelido_bloqueado") {
      irParaIdentificacao(dados.mensagem);
    } else if (dados.erro === "captcha_necessario") {
      // Token recusado: não mostra outro widget sozinho. Ele pode aprovar sem
      // clique, e a tela ficaria repetindo o pedido ao servidor sem parar.
      if (tokenCaptcha) falharCaptchaDoJogo();
      else {
        pedirCaptcha(dados, {
          antesDe: el.maquina,
          aoConfirmar: tentar,
          aoFalhar: falharCaptchaDoJogo,
        });
      }
    } else {
      mostrarErroGeral(dados.mensagem || MENSAGEM_SEM_CONEXAO);
    }
  } catch {
    mostrarErroGeral(MENSAGEM_SEM_CONEXAO);
  } finally {
    destravar();
  }
}

// A máquina só aparece depois que o servidor aceita o apelido e o captcha. O
// primeiro pedido vai sem token: se a pessoa já confirmou hoje, entra direto; se
// não, o servidor pede o captcha, e o pedido se repete com o token.
async function identificar(tokenCaptcha) {
  if (el.continuar.disabled) return; // já está conferindo
  const digitado = validarApelido(el.apelido.value);
  if (!digitado) {
    irParaIdentificacao(MENSAGEM_APELIDO_INVALIDO);
    return;
  }
  limparTela();
  el.continuar.disabled = true;
  let erro = null;
  try {
    const { ok, dados } = await conferirApelido(digitado, tokenCaptcha);
    // Um Wi-Fi com tela de login responde 200 com outra página: sem apelido, não vale.
    if (ok && dados.apelido) apelido = dados.apelido;
    else if (dados.erro === "captcha_necessario" && !tokenCaptcha) {
      pedirCaptcha(dados, {
        antesDe: el.jogo,
        aoConfirmar: identificar,
        aoFalhar: falharCaptchaDaEntrada,
      });
      return;
    } else if (dados.erro === "captcha_necessario") {
      // Token recusado: espera um novo clique, como em `tentar`.
      erro = mensagemCaptchaFalhou("Continuar");
    } else erro = dados.mensagem || MENSAGEM_SEM_CONEXAO;
  } catch {
    erro = MENSAGEM_SEM_CONEXAO;
  } finally {
    el.continuar.disabled = false;
  }
  if (erro) irParaIdentificacao(erro);
  else irParaJogo();
}

el.identificacao.addEventListener("submit", (evento) => {
  evento.preventDefault();
  identificar();
});

el.trocar.addEventListener("click", () => irParaIdentificacao());

el.som.addEventListener("click", () => {
  som.alternar();
  mostrarBotaoDeSom();
});

el.jogar.addEventListener("click", () => (pendente ? jogarSegunda() : tentar()));

// O pop-up só avisa. Fechado (botão ou Esc), o foco vai para o "Jogar" da
// máquina, o único que gira a segunda etapa.
el.passagemContinuar.addEventListener("click", () => el.passagem.close());
el.passagem.addEventListener("close", () => {
  if (pendente) el.jogar.focus();
});

// Fechado o aviso (botão ou Esc), aparece o contador das próximas jogadas.
el.avisoHistoricoOk.addEventListener("click", () => el.avisoHistorico.close());
el.avisoHistorico.addEventListener("close", () => {
  contador.atualizar();
  el.jogar.focus({ preventScroll: true });
});

el.botaoDetalhe.addEventListener("click", () => {
  const abrir = el.detalhe.hidden;
  el.detalhe.hidden = !abrir;
  el.botaoDetalhe.setAttribute("aria-expanded", String(abrir));
});

// Aba aberta na virada do dia: o contador some junto com o histórico. Com a
// tentativa ou o aviso em aberto, ele espera, para não aparecer antes da hora.
setInterval(() => {
  if (!jogando && !pendente && !el.avisoHistorico.open) contador.atualizar();
}, INTERVALO_CONTADOR_MS);

mostrarBotaoDeSom();
historico.iniciar();
