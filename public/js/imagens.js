// Imagens criadas pela tela. São só enfeite (o texto ao lado já diz o que elas
// mostram), por isso o alt fica vazio.

export function criarImagem(endereco) {
  const imagem = document.createElement("img");
  imagem.src = endereco;
  imagem.alt = "";
  return imagem;
}

export function criarImagemDoSimbolo(id) {
  return criarImagem(`/img/simbolos/${id}.svg`);
}

// A imagem dentro de um círculo: histórico e aviso da segunda etapa.
export function criarMedalha(imagem) {
  const medalha = document.createElement("span");
  medalha.className = "medalha";
  medalha.append(imagem);
  return medalha;
}
