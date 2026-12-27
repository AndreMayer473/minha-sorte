// Contador abaixo do botão "Jogar". A primeira tentativa do dia é a que vale
// para o histórico: depois dela o rótulo muda e só as seguintes são contadas.
// O número vem sempre do servidor; o navegador só o lembra (localStorage) para
// mostrar certo ao recarregar a página. Não limita nada: isso é do servidor.

const CHAVE = "ms_contador";
const ROTULO_ANTES = "Tentativas de hoje";
const ROTULO_DEPOIS = "Jogadas extras de hoje";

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

export function criarContador(rotulo, texto) {
  function desenhar(numero) {
    rotulo.textContent = numero === 0 ? ROTULO_ANTES : ROTULO_DEPOIS;
    texto.textContent = String(Math.max(0, numero - 1));
  }

  return {
    atualizar() {
      desenhar(ler());
    },
    registrar(numero) {
      ultimo = { dia: hoje(), numero };
      try {
        localStorage.setItem(CHAVE, JSON.stringify(ultimo));
      } catch {
        // sem armazenamento: o contador vale até recarregar a página
      }
      desenhar(numero);
    },
  };
}
