// Widget do Cloudflare Turnstile. O script da Cloudflare só é baixado quando o
// servidor pede o captcha: quem só olha o histórico não o carrega. Quem decide se
// o token vale é o servidor (invariante 11).

// A Cloudflare exige este endereço exato (não copiar o arquivo para o site).
const URL_SCRIPT = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
const LARGURA_MINIMA_PX = 300; // o tamanho "flexible" não encolhe além disso

let carregamento = null;

function carregarScript() {
  carregamento ??= new Promise((resolver, recusar) => {
    const script = document.createElement("script");
    script.src = URL_SCRIPT;
    const falhar = () => {
      script.remove();
      carregamento = null; // permite tentar de novo
      recusar(new Error("script do captcha não carregou"));
    };
    // Um bloqueador pode entregar um arquivo vazio: carrega, mas não cria nada.
    script.onload = () => (window.turnstile ? resolver(window.turnstile) : falhar());
    script.onerror = falhar;
    document.head.append(script);
  });
  return carregamento;
}

export function criarCaptcha(caixa) {
  let widget = null;
  let pedidoAtual = 0; // muda a cada mostrar/remover: descarta o que chegar atrasado

  function remover() {
    pedidoAtual += 1;
    if (widget !== null) window.turnstile.remove(widget);
    widget = null;
    caixa.hidden = true;
  }

  async function mostrar(chaveSite, { aoConfirmar, aoFalhar }) {
    remover();
    const pedido = pedidoAtual;
    const seAtual = (acao) => (valor) => {
      if (pedido === pedidoAtual) acao(valor);
    };
    const falhar = seAtual(() => aoFalhar());
    caixa.hidden = false;
    try {
      const turnstile = await carregarScript();
      if (pedido !== pedidoAtual) return; // a pessoa já saiu daqui
      widget = turnstile.render(caixa, {
        sitekey: chaveSite,
        language: "pt-br",
        theme: "light",
        size: caixa.clientWidth < LARGURA_MINIMA_PX ? "compact" : "flexible",
        retry: "never", // falhou: a pessoa decide se tenta de novo
        callback: seAtual(aoConfirmar),
        "error-callback": falhar,
        "unsupported-callback": falhar,
      });
    } catch {
      falhar();
    }
  }

  return { mostrar, remover };
}
