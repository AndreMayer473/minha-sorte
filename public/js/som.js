// Som da máquina: a música do giro, o som da parada de cada rolo e a comemoração
// do trio. Tudo é gerado pelo navegador (Web Audio), a partir das notas de
// musicas.js: não há arquivo de áudio para baixar.
// Só toca o que o app.js manda; nada aqui conhece nem decide o resultado.

import { giro, vitoria } from "./musicas.js";

const CHAVE = "ms_som";
const VOLUME = 0.7;

function lerLigado() {
  try {
    return localStorage.getItem(CHAVE) !== "desligado";
  } catch {
    return true; // armazenamento bloqueado: vale o padrão, ligado
  }
}

const frequencia = (midi) => 440 * 2 ** ((midi - 69) / 12);

export function criarSom() {
  let ligado = lerLigado();
  let contexto = null; // o "aparelho de som" do navegador; nasce no primeiro clique
  let geral = null; // volume de tudo: 0 quando o som está desligado
  let musica = null; // volume só da música que está tocando, para poder cortá-la
  let ondaPulso = null;
  let ruido = null;

  function criarVolume(valor, destino) {
    const volume = contexto.createGain();
    volume.gain.value = valor;
    volume.connect(destino);
    return volume;
  }

  // Os dois sons de videogame antigo que o navegador não traz prontos.
  function criarSonsDe8Bits() {
    // Onda que passa só 1/4 do tempo "em cima": mais fina e metálica que a quadrada.
    const parciais = Float32Array.from({ length: 64 }, (_, n) =>
      n === 0 ? 0 : (2 / (n * Math.PI)) * Math.sin((n * Math.PI) / 4),
    );
    ondaPulso = contexto.createPeriodicWave(parciais, new Float32Array(64));
    // Chiado: 1 s de números ao acaso, que serve de bateria.
    ruido = contexto.createBuffer(1, contexto.sampleRate, contexto.sampleRate);
    ruido.getChannelData(0).forEach((_, i, amostras) => {
      amostras[i] = Math.random() * 2 - 1;
    });
  }

  function criarFonte({ onda, vibrato, deslize }, midi, inicio, fim) {
    if (onda === "ruido") {
      const chiado = contexto.createBufferSource();
      chiado.buffer = ruido;
      return chiado;
    }
    const nota = contexto.createOscillator();
    if (onda === "pulso") nota.setPeriodicWave(ondaPulso);
    else nota.type = onda;
    nota.frequency.setValueAtTime(frequencia(midi), inicio);
    if (deslize) nota.frequency.exponentialRampToValueAtTime(deslize.hz, inicio + deslize.em);
    if (vibrato) {
      const tremor = contexto.createOscillator();
      tremor.frequency.value = 6; // vezes por segundo
      tremor.connect(criarVolume(12, nota.detune)); // 12 centésimos de semitom
      tremor.start(inicio);
      tremor.stop(fim);
    }
    return nota;
  }

  function tocarNota(destino, faixa, [midi, comeco, duracao], agora) {
    const inicio = agora + comeco;
    const fim = inicio + duracao;
    const volume = criarVolume(0, destino);
    volume.gain.setValueAtTime(0, inicio);
    volume.gain.linearRampToValueAtTime(faixa.forca, inicio + 0.005); // sem isso, estala
    if (faixa.sustentada) {
      volume.gain.setValueAtTime(faixa.forca, fim - 0.03);
      volume.gain.linearRampToValueAtTime(0, fim);
    } else {
      volume.gain.exponentialRampToValueAtTime(0.001, fim);
    }
    const fonte = criarFonte(faixa, midi, inicio, fim);
    fonte.connect(volume);
    fonte.start(inicio);
    fonte.stop(fim);
  }

  function tocar(faixas, destino, atraso) {
    const agora = contexto.currentTime + atraso;
    for (const faixa of faixas) {
      for (const nota of faixa.notas) tocarNota(destino, faixa, nota, agora);
    }
  }

  function pararMusica() {
    musica?.gain.setTargetAtTime(0, contexto.currentTime, 0.02);
    musica = null;
  }

  // Uma música por vez: a nova corta a que ainda estiver tocando.
  function tocarMusica(faixas, atraso) {
    pararMusica();
    musica = criarVolume(1, geral);
    tocar(faixas, musica, atraso);
  }

  return {
    ligado: () => ligado,

    alternar() {
      ligado = !ligado;
      if (contexto) geral.gain.setTargetAtTime(ligado ? VOLUME : 0, contexto.currentTime, 0.01);
      try {
        localStorage.setItem(CHAVE, ligado ? "ligado" : "desligado");
      } catch {
        // sem armazenamento: a escolha vale até recarregar a página
      }
    },

    // Chamar dentro do clique: o navegador só libera som depois de um gesto da
    // pessoa. Sem suporte a som, `contexto` fica null e o jogo segue mudo.
    preparar() {
      if (!ligado) return;
      try {
        if (!contexto) {
          contexto = new AudioContext();
          geral = criarVolume(VOLUME, contexto.destination);
          criarSonsDe8Bits();
        }
        if (contexto.state !== "running") contexto.resume().catch(() => {});
      } catch {
        contexto = null;
      }
    },

    comecarGiro() {
      if (ligado && contexto) tocarMusica(giro.musica, 0.02);
    },

    pararGiro: pararMusica,

    tocarParada() {
      if (ligado && contexto?.state === "running") tocar(giro.parada, geral, 0);
    },

    // Só para trio que já apareceu na tela. Sem trio, silêncio.
    tocarVitoria({ longa = false } = {}) {
      if (!ligado || contexto?.state !== "running") return;
      tocarMusica(longa ? vitoria.longa : vitoria.curta, 0.05);
    },
  };
}
