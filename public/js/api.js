// Conversa com o servidor. O sorteio é sempre do servidor (invariante 4):
// a tela só envia o apelido (e o token do captcha) e anima o que recebe.

// Sem resposta não dá para saber se o servidor contou a tentativa: o texto
// não afirma nada sobre isso.
export const MENSAGEM_SEM_CONEXAO = "Não foi possível falar com o servidor.";

async function enviar(endereco, corpo) {
  const resposta = await fetch(endereco, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
  });
  let dados = {};
  try {
    dados = await resposta.json();
  } catch {
    // resposta sem JSON: fica com o objeto vazio e a tela mostra o erro geral
  }
  return { ok: resposta.ok, dados };
}

function enviarApelido(endereco, apelido, tokenCaptcha) {
  const corpo = { apelido };
  if (tokenCaptcha) corpo.token_captcha = tokenCaptcha;
  return enviar(endereco, corpo);
}

// Só confere o apelido e o captcha da entrada: não joga nem conta tentativa.
export const conferirApelido = (apelido, tokenCaptcha) =>
  enviarApelido("/api/apelido", apelido, tokenCaptcha);

export const jogar = (apelido, tokenCaptcha) =>
  enviarApelido("/api/tentativas", apelido, tokenCaptcha);

export async function buscarHistorico() {
  const resposta = await fetch("/api/historico");
  if (!resposta.ok) throw new Error(`histórico: ${resposta.status}`);
  return resposta.json();
}
