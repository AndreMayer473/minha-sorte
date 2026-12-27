// As músicas do jogo, só como dados: quem toca é o som.js.
//
// Música = lista de faixas que tocam juntas, como os instrumentos de uma banda.
// Faixa = { onda, forca, notas } e, se precisar:
//   sustentada: a nota fica no mesmo volume até o fim (sem isso, começa forte e some);
//   vibrato: a nota treme de leve, como num trompete;
//   deslize: { hz, em }: a nota escorrega até `hz` em `em` segundos.
// Nota = [altura, começo, duração], em segundos. Altura em número MIDI: 60 é o dó
// central, e cada unidade é um semitom. Na onda "ruido" (bateria) ela não conta.

// As escolhidas pelo usuário (CONTEXTO_DESIGN.md, 7.2). As outras ficam guardadas:
// para usar, troque o nome aqui.
const GIRO = "classico";
const VITORIA = "fanfarra";

// Notas em fila, uma a cada `passo` segundos.
const emFila = (alturas, passo, duracao, inicio = 0) =>
  alturas.map((altura, i) => [altura, inicio + i * passo, duracao]);

const batidas = (duracao, ...comecos) => comecos.map((comeco) => [0, comeco, duracao]);

// Altura MIDI de uma frequência, para os efeitos que não são notas musicais.
const deHz = (hz) => 69 + 12 * Math.log2(hz / 440);

// O giro mais longo dura 1,9 s (animacao.js). `musica` é a mesma em toda jogada,
// e `parada`, a mesma nos três rolos: o som não pode dar pista do resultado.
const GIROS = {
  // A primeira música do jogo: caixinha alegre, sem bateria. Não apagar.
  classico: {
    musica: [
      {
        onda: "square",
        forca: 0.22,
        notas: emFila(
          [72, 76, 79, 84, 77, 81, 84, 81, 79, 83, 86, 83, 84, 79, 76, 79, 84, 88, 91], 0.1, 0.14,
        ),
      },
      { onda: "triangle", forca: 0.5, notas: emFila([60, 65, 67, 60, 72], 0.4, 0.35) },
    ],
    parada: [
      { onda: "triangle", forca: 0.9, notas: [[deHz(520), 0, 0.12]], deslize: { hz: 140, em: 0.1 } },
    ],
  },

  // Fliperama de 8 bits: melodia, arpejo rápido, baixo em oitavas e bateria.
  // Um acorde a cada 0,4 s: dó, si bemol, fá, sol e dó.
  arcade: {
    musica: [
      {
        onda: "pulso",
        forca: 0.26,
        notas: [
          [76, 0, 0.1], [79, 0.1, 0.1], [84, 0.2, 0.19],
          [86, 0.4, 0.1], [82, 0.5, 0.1], [77, 0.6, 0.19],
          [81, 0.8, 0.1], [84, 0.9, 0.1], [89, 1, 0.19],
          [91, 1.2, 0.1], [89, 1.3, 0.1], [86, 1.4, 0.1], [83, 1.5, 0.1],
          [84, 1.6, 0.1], [88, 1.7, 0.1], [91, 1.8, 0.1],
        ],
      },
      {
        onda: "square",
        forca: 0.09,
        notas: emFila(
          [
            60, 64, 67, 72, 60, 64, 67, 72, 58, 62, 65, 70, 58, 62, 65, 70,
            57, 60, 65, 69, 57, 60, 65, 69, 59, 62, 67, 71, 59, 62, 67, 71,
            60, 64, 67, 72, 76, 79,
          ],
          0.05, 0.05,
        ),
      },
      {
        onda: "triangle",
        forca: 0.45,
        notas: emFila(
          [48, 60, 48, 60, 46, 58, 46, 58, 41, 53, 41, 53, 43, 55, 43, 55, 48, 60, 48], 0.1, 0.1,
        ),
      },
      { onda: "ruido", forca: 0.16, notas: batidas(0.08, 0.2, 0.6, 1, 1.4, 1.8) },
      { onda: "ruido", forca: 0.06, notas: batidas(0.03, 0, 0.1, 0.3, 0.4, 0.5, 0.7, 0.8, 0.9, 1.1, 1.2, 1.3, 1.5, 1.6, 1.7) },
    ],
    parada: [
      { onda: "pulso", forca: 0.5, notas: [[deHz(900), 0, 0.09]], deslize: { hz: 220, em: 0.07 } },
      { onda: "ruido", forca: 0.3, notas: batidas(0.06, 0) },
    ],
  },
};

// `curta`: trio na primeira etapa. `longa`: trio também na segunda.
const VITORIAS = {
  // A primeira comemoração, trocada pela fanfarra.
  classica: {
    curta: [
      {
        onda: "square",
        forca: 0.25,
        notas: [[79, 0, 0.12], [84, 0.1, 0.12], [88, 0.2, 0.12], [91, 0.3, 0.45], [84, 0.3, 0.45]],
      },
    ],
    longa: [
      {
        onda: "square",
        forca: 0.25,
        notas: [
          [79, 0, 0.14], [84, 0.12, 0.14], [88, 0.24, 0.14], [91, 0.36, 0.3], [84, 0.36, 0.3],
          [88, 0.66, 0.14], [91, 0.78, 0.14], [96, 0.92, 0.9], [91, 0.92, 0.9], [88, 0.92, 0.9],
        ],
      },
    ],
  },

  // Fanfarra de fim de fase: "ta-ta-ta TAAA", em acordes, com bateria. A longa
  // repete o chamado mais alto e termina num acorde sustentado, com brilho.
  fanfarra: {
    curta: [
      {
        onda: "pulso",
        forca: 0.26,
        sustentada: true,
        vibrato: true,
        notas: [[67, 0, 0.08], [67, 0.1, 0.08], [67, 0.2, 0.08], [72, 0.3, 0.27], [74, 0.6, 0.09], [76, 0.7, 0.6]],
      },
      {
        onda: "square",
        forca: 0.1,
        sustentada: true,
        notas: [
          [64, 0, 0.08], [64, 0.1, 0.08], [64, 0.2, 0.08],
          [67, 0.3, 0.27], [64, 0.3, 0.27], [71, 0.6, 0.09], [67, 0.6, 0.09], [72, 0.7, 0.6], [67, 0.7, 0.6],
        ],
      },
      { onda: "triangle", forca: 0.32, notas: [[48, 0, 0.28], [60, 0.3, 0.3], [55, 0.6, 0.1], [60, 0.7, 0.6]] },
      { onda: "ruido", forca: 0.14, notas: batidas(0.07, 0, 0.1, 0.2, 0.6) },
      { onda: "ruido", forca: 0.15, notas: batidas(0.35, 0.3, 0.7) },
    ],
    longa: [
      {
        onda: "pulso",
        forca: 0.26,
        sustentada: true,
        vibrato: true,
        notas: [
          [67, 0, 0.08], [67, 0.1, 0.08], [67, 0.2, 0.08], [72, 0.3, 0.27], [74, 0.6, 0.09], [76, 0.7, 0.27],
          [77, 1, 0.08], [77, 1.1, 0.08], [77, 1.2, 0.08], [79, 1.3, 0.27], [81, 1.6, 0.09], [83, 1.7, 0.18],
          [84, 1.9, 1.2],
        ],
      },
      {
        onda: "square",
        forca: 0.1,
        sustentada: true,
        notas: [
          [64, 0, 0.08], [64, 0.1, 0.08], [64, 0.2, 0.08],
          [67, 0.3, 0.27], [64, 0.3, 0.27], [71, 0.6, 0.09], [67, 0.6, 0.09], [72, 0.7, 0.27], [67, 0.7, 0.27],
          [72, 1, 0.08], [72, 1.1, 0.08], [72, 1.2, 0.08],
          [74, 1.3, 0.27], [71, 1.3, 0.27], [77, 1.6, 0.09], [72, 1.6, 0.09], [79, 1.7, 0.18], [74, 1.7, 0.18],
          [79, 1.9, 1.2], [76, 1.9, 1.2],
        ],
      },
      {
        onda: "triangle",
        forca: 0.32,
        notas: [
          [48, 0, 0.28], [60, 0.3, 0.3], [55, 0.6, 0.1], [60, 0.7, 0.3], [53, 1, 0.3],
          [55, 1.3, 0.3], [53, 1.6, 0.1], [55, 1.7, 0.2], [60, 1.9, 1.2],
        ],
      },
      { onda: "square", forca: 0.05, notas: emFila([84, 88, 91, 96, 100, 103, 108, 103, 100, 96, 91, 96, 100, 103, 108], 0.07, 0.12, 2) },
      { onda: "ruido", forca: 0.14, notas: batidas(0.07, 0, 0.1, 0.2, 0.6, 1, 1.1, 1.2, 1.6, 1.7, 1.75, 1.8, 1.85) },
      { onda: "ruido", forca: 0.15, notas: batidas(0.35, 0.3, 0.7, 1.3) },
      { onda: "ruido", forca: 0.18, notas: batidas(0.9, 1.9) },
    ],
  },
};

export const giro = GIROS[GIRO];
export const vitoria = VITORIAS[VITORIA];
