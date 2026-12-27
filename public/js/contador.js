// Contador "Jogadas fora do histórico", abaixo do botão "Jogar". A primeira
// tentativa do dia é a que vale para o histórico: antes dela o contador fica
// escondido, e depois só as seguintes são contadas.
// O número vem sempre do servidor; o navegador só o lembra (localStorage) para
// mostrar certo ao recarregar a página. Não limita nada: isso é do servidor.

const CHAVE = "ms_contador";

// A data de hoje em Brasília (invariante 16), como "2026-12-26".
function hoje() {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(new Date());
}

let ultimo = null; // cópia em memória, para quando o armazenamento está bloqueado

function ler() {
  let guardado = ultimo;
  try {
    guardado = JSON.parse(localStorage.getItem(CHAVE)) ?? ultimo;
  } catch {
    // armazenamento bloqueado ou conteúdo estranho: vale a cópia em memória
  }
  return guardado?.dia === hoje() && Number.isInteger(guardado.numero) ? guardado.numero : 0;
}

export function criarContador(bloco, texto) {
  return {
    // Mostra na tela o que está guardado.
    atualizar() {
      const numero = ler();
      bloco.hidden = numero === 0;
      texto.textContent = String(Math.max(0, numero - 1));
    },
    // Tira da tela um número antigo: aba aberta desde ontem, cookie apagado.
    esconder() {
      bloco.hidden = true;
    },
    // Só guarda: quem decide a hora de mostrar é o app.js.
    registrar(numero) {
      ultimo = { dia: hoje(), numero };
      try {
        localStorage.setItem(CHAVE, JSON.stringify(ultimo));
      } catch {
        // sem armazenamento: o contador vale até recarregar a página
      }
    },
  };
}
