// Primeiro passo da tela: conferir o apelido antes de mostrar a máquina.
// É só uma resposta rápida para a pessoa: quem decide é o servidor
// (src/models/regras/apelido.py), que valida de novo em cada tentativa.
// O filtro de palavrões roda só lá (POST /api/apelido, ao clicar em
// "Continuar"): a lista não vai para o navegador.

// Igual a MENSAGENS_DE_ERRO["apelido_invalido"]; tests/test_tela.py confere.
export const MENSAGEM_APELIDO_INVALIDO =
  "Use de 2 a 20 caracteres: letras, números, espaço, ponto, hífen ou sublinhado.";

const PERMITIDO = /^[\p{L}\p{Nd} ._-]{2,20}$/u;
const LETRAS_INVISIVEIS = /[\u115f\u1160\u3164\uffa0]/;

// O apelido normalizado, ou null se for inválido.
export function validarApelido(texto) {
  const apelido = texto.normalize("NFC").trim().replace(/ {2,}/g, " ");
  return PERMITIDO.test(apelido) && !LETRAS_INVISIVEIS.test(apelido) ? apelido : null;
}
