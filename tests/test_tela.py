"""Conferências da tela que não precisam de navegador."""

import re
from pathlib import Path

from src.models.regras.classificacao import Categoria
from src.models.regras.limites import LIMITE_IP, TAMANHO_HISTORICO
from src.models.regras.probabilidades import CHANCE_TRIO_NA_PRIMEIRA, CHANCE_TRIO_NA_SEGUNDA
from src.models.regras.simbolos import NOMES, PLURAIS, SIMBOLOS_POR_ETAPA
from src.views.textos import MENSAGENS_DE_ERRO

PUBLIC = Path(__file__).resolve().parents[1] / "public"
HTML = (PUBLIC / "index.html").read_text(encoding="utf-8")
VERSOES = (PUBLIC / "versoes.html").read_text(encoding="utf-8")


def _js(nome: str) -> str:
    return (PUBLIC / "js" / nome).read_text(encoding="utf-8")


def test_aviso_de_privacidade_aparece_antes_de_jogar():
    aviso = re.search(r'<p id="aviso-privacidade"[^>]*>(.*?)</p>', HTML).group(1)
    assert aviso == (
        "Seu apelido e o resultado da sua primeira tentativa do dia aparecem no histórico público."
    )
    assert HTML.index('id="aviso-privacidade"') < HTML.index('id="jogo"')


def test_mensagem_de_apelido_invalido_igual_a_do_servidor():
    assert f'"{MENSAGENS_DE_ERRO["apelido_invalido"]}"' in _js("identificacao.js")


def test_apelido_recusado_volta_para_a_identificacao():
    app = _js("app.js")
    for codigo in ("apelido_invalido", "apelido_bloqueado"):
        assert codigo in MENSAGENS_DE_ERRO
        assert f'dados.erro === "{codigo}"' in app


def test_captcha_da_entrada_vem_antes_da_maquina():
    # CONTEXTO_DESIGN.md, 7.2: logo após "Continuar", antes de o jogo aparecer.
    assert HTML.index('id="continuar"') < HTML.index('id="captcha"') < HTML.index('id="jogo"')
    assert re.search(r'<div id="captcha"[^>]* hidden>', HTML)
    app = _js("app.js")
    assert re.search(r"antesDe: el\.jogo,\s+aoConfirmar: identificar,", app)
    assert re.search(r"antesDe: el\.maquina,\s+aoConfirmar: tentar,", app)


def test_historico_reconhece_o_plural_de_cada_simbolo():
    # O desenho do trio no histórico é escolhido pelo plural que está na frase.
    bloco = re.search(r"SIMBOLO_DO_PLURAL = \{(.*?)\}", _js("historico.js"), re.S).group(1)
    pares = dict(re.findall(r'(\w+): "(\w+)"', bloco))
    assert pares == {plural: simbolo for simbolo, plural in PLURAIS.items()}


def test_maquina_comeca_escondida_ate_a_identificacao():
    assert re.search(r'<section id="jogo"[^>]* hidden>', HTML)
    assert HTML.index('id="identificacao"') < HTML.index('id="jogo"')


def test_contador_fica_abaixo_do_botao_jogar_e_comeca_escondido():
    # CONTEXTO_DESIGN.md, 7.2.
    contador = re.search(r'<p id="contador"[^>]* hidden>.*?</p>', HTML, re.S)
    assert HTML.index('id="jogar"') < contador.start()
    assert "<span>Jogadas fora do histórico</span>" in contador.group(0)
    assert "Tentativas de hoje" not in HTML


def test_aviso_do_historico_aparece_so_na_primeira_do_dia_sem_trio():
    # CONTEXTO_DESIGN.md, 7.2: resultado, pausa, aviso; o contador vem ao fechar.
    app = _js("app.js")
    assert app.count("avisoHistorico.showModal()") == 1
    assert re.search(
        r"\} else \{\s+mostrarResultado\(dados\);\s+if \(primeiraDoDia\) \{"
        r"\s+await esperar\(PAUSA_ANTES_DO_AVISO_MS\);\s+el\.avisoHistorico\.showModal\(\);",
        app,
    )
    assert re.search(
        r'avisoHistorico\.addEventListener\("close", \(\) => \{\s+contador\.atualizar\(\);', app
    )
    # Antes disso o contador não aparece, nem pelo relógio de 10 s.
    assert "if (primeiraDoDia) contador.esconder();" in app
    assert "if (!jogando && !pendente && !el.avisoHistorico.open) contador.atualizar();" in app
    pop_up = re.search(r'<dialog id="aviso-historico".*?</dialog>', HTML, re.S).group(0)
    assert "As próximas jogadas de hoje não vão aparecer no histórico." in pop_up
    assert ">OK</button>" in pop_up


def test_linha_da_etapa_fica_abaixo_do_contador():
    # CONTEXTO_DESIGN.md, 7.2.
    assert (
        HTML.index('id="contador-texto"')
        < HTML.index('id="etapa-texto"')
        < HTML.index('id="resultado"')
    )


def test_faq_vem_depois_do_historico_e_repete_os_numeros_do_servidor():
    # O texto do FAQ é fixo no HTML: mudou uma regra, este teste avisa.
    assert HTML.index('id="lista-historico"') < HTML.index('class="faq"')
    faq = re.search(r'<section class="faq".*?</section>', HTML, re.S).group(0)
    primeira, segunda = CHANCE_TRIO_NA_PRIMEIRA, CHANCE_TRIO_NA_SEGUNDA
    assert f"Na primeira etapa, {primeira.percentual} ({primeira.aproximacao} jogadas)." in faq
    assert f"Na segunda, {segunda.percentual} ({segunda.aproximacao} jogadas)." in faq
    assert f"as {TAMANHO_HISTORICO} mais recentes" in faq
    assert (
        f"{len(SIMBOLOS_POR_ETAPA[2])} símbolos em cada rolo, em vez de {len(SIMBOLOS_POR_ETAPA[1])}"
        in faq
    )
    for categoria in Categoria:
        assert f"<strong>{categoria.value.capitalize()}:</strong>" in faq


def test_pagina_nao_revela_o_limite_de_tentativas():
    # CONTEXTO_DESIGN.md, 7.4. Vale também para a página de versões.
    for pagina in (HTML, VERSOES):
        assert "limite de tentativas" not in pagina.lower()
        assert not re.search(rf"\b{LIMITE_IP}\b", pagina)
        assert "robô" not in pagina
    assert "captcha" not in VERSOES.lower()


def test_rodape_mostra_a_versao_mais_nova_nas_duas_paginas():
    # CONTEXTO_DESIGN.md, 7.1. O número é fixo no HTML: esqueceu um lugar, este teste avisa.
    versoes = [
        (int(maior), int(menor))
        for maior, menor in re.findall(r"<h2[^>]*>Versão (\d+)\.(\d+)</h2>", VERSOES)
    ]
    assert versoes and versoes == sorted(set(versoes), reverse=True)  # da mais nova para a mais antiga
    for pagina in (HTML, VERSOES):
        rodape = re.search(r'<footer class="rodape">(.*?)</footer>', pagina, re.S).group(1)
        texto = re.sub(r"<[^>]*>", "", re.sub(r"<img[^>]*>", "♥", rodape)).strip()
        assert re.fullmatch(r"Feito com ♥ por André Mayer - Versão: \d+\.\d+", texto)
        autor = re.search(r'<a [^>]*href="https://github\.com/AndreMayer473"[^>]*>(.*?)</a>', rodape).group(1)
        assert autor.startswith("Feito com ") and autor.endswith(" por André Mayer")
        maior, menor = re.search(
            r'<a [^>]*href="/versoes\.html"[^>]*>Versão: (\d+)\.(\d+)</a>', rodape
        ).groups()
        assert (int(maior), int(menor)) == versoes[0]
        assert 'src="/img/coracao.svg"' in rodape
    assert (PUBLIC / "img" / "coracao.svg").is_file()


def test_pop_up_da_segunda_etapa_nao_gira_a_maquina():
    # CONTEXTO_DESIGN.md, 7.2: ele só avisa e fecha.
    pop_up = re.search(r'<dialog id="passagem".*?</dialog>', HTML, re.S).group(0)
    assert ">Continuar</button>" in pop_up
    assert "Jogar</button>" not in pop_up
    assert 'passagemContinuar.addEventListener("click", () => el.passagem.close())' in _js("app.js")


def test_nome_do_simbolo_na_maquina_comeca_com_maiuscula():
    # CONTEXTO_DESIGN.md, 7.2.
    assert list(NOMES.values()) == ["Tucano", "Guaraná", "Onça", "Arara", "Trevo"]


def test_existe_um_svg_para_cada_simbolo():
    for simbolo in SIMBOLOS_POR_ETAPA[2]:
        assert (PUBLIC / "img" / "simbolos" / f"{simbolo}.svg").is_file(), simbolo


def test_javascript_nunca_usa_innerhtml():
    # Invariante 12: apelido e frases entram só com textContent.
    for arquivo in (PUBLIC / "js").glob("*.js"):
        texto = arquivo.read_text(encoding="utf-8")
        assert not re.search(r"\.(innerHTML|outerHTML)\b|insertAdjacentHTML", texto), arquivo.name


def test_css_usa_cores_so_nas_variaveis():
    # Princípio 7 do CONTEXTO_DESIGN.md: nenhum hex fora do bloco :root.
    css = (PUBLIC / "css" / "estilo.css").read_text(encoding="utf-8")
    fora_do_root = css.split("}", 1)[1]
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b", fora_do_root)


def test_botao_de_som_comeca_ligado_e_fica_na_barra_do_jogador():
    # CONTEXTO_DESIGN.md, 7.2: ligado de início, com botão que a pessoa controla.
    barra = re.search(r'<div class="jogador">.*?</div>', HTML, re.S).group(0)
    botao = re.search(r'<button id="som".*?</button>', barra, re.S).group(0)
    assert 'aria-label="Som" aria-pressed="true"' in botao
    for desenho in re.findall(r'src="/(img/[^"]+)"', botao):
        assert (PUBLIC / desenho).is_file(), desenho


def test_som_nao_da_pista_do_resultado():
    # CONTEXTO_DESIGN.md, 4.2: a música do giro é igual em toda jogada, e a
    # comemoração só toca depois de um trio que já apareceu.
    app = _js("app.js")
    assert "som.comecarGiro();" in app and "som.tocarParada)" in app  # sem dizer o que saiu
    assert app.count("som.tocarVitoria(") == 3
    primeira = re.search(r"async function girarPrimeira.*?\n}", app, re.S).group(0)
    assert primeira.index("if (!dados.etapa2) return;") < primeira.index("som.tocarVitoria()")
    com_sorte = re.search(r'"com_sorte"\) \{(.*?)\n  \}', app, re.S).group(1)
    assert "som." not in com_sorte


def test_musicas_escolhidas_pelo_usuario():
    # CONTEXTO_DESIGN.md, 7.2.
    musicas = _js("musicas.js")
    for escolha, nome in (("GIRO", "classico"), ("VITORIA", "fanfarra")):
        assert f'const {escolha} = "{nome}";' in musicas
        assert re.search(rf"^  {nome}: \{{", musicas, re.M), nome
