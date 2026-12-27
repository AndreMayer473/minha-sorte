"""Testes da API (testes obrigatórios 5 a 9), com o repositório em memória."""

import threading
from datetime import datetime, timedelta
from itertools import count

import pytest

from src.controllers.dependencias import obter_repositorio
from src.controllers.tentativas import COOKIE_NAVEGADOR
from src.models.dados.repositorio import ErroDeDados
from src.models.regras import sorteio
from src.models.regras.dia import FUSO
from src.models.regras.limites import Situacao
from src.models.regras.simbolos import SIMBOLOS_POR_ETAPA
from src.views.textos import AVISO_LIMITE, MENSAGENS_DE_ERRO


def jogar(cliente, apelido="Ana", **extra):
    return cliente.post("/api/tentativas", json={"apelido": apelido, **extra})


# --- Resposta de uma tentativa ---------------------------------------------


def test_tentativa_responde_simbolos_categoria_textos_e_numero(cliente):
    r = jogar(cliente, "André")
    assert r.status_code == 200
    dados = r.json()
    assert dados["numero_tentativa"] == 1
    assert [s["id"] for s in dados["etapa1"]] and len(dados["etapa1"]) == 3
    assert {s["id"] for s in dados["etapa1"]} <= set(SIMBOLOS_POR_ETAPA[1])
    assert dados["categoria"] in {"sorte raríssima", "muita sorte", "com sorte", "sem sorte"}
    assert dados["textos"]["resultado"][0].startswith("André, você")
    assert len(dados["textos"]["detalhe"]) == 2
    assert dados["no_historico"] is True


@pytest.mark.parametrize(
    ("escolher", "resultado", "tem_etapa2"),
    [
        (lambda simbolos: simbolos[0], "sorte_rarissima", True),
        (lambda simbolos, n=count(): simbolos[next(n) % 3], "sem_sorte", False),
    ],
    ids=["com_trio", "sem_trio"],
)
def test_segunda_etapa_so_vem_com_trio_na_primeira(
    cliente, monkeypatch, escolher, resultado, tem_etapa2
):
    monkeypatch.setattr(sorteio.secrets, "choice", escolher)
    dados = jogar(cliente).json()
    assert dados["resultado"] == resultado
    assert (dados["etapa2"] is not None) == tem_etapa2
    assert (dados["textos"]["passagem"] is not None) == tem_etapa2
    # O item guardado (com ou sem segunda etapa) volta inteiro no histórico.
    assert cliente.get("/api/historico").json()["itens"] == [dados["item_historico"]]


def test_cookie_do_navegador_e_httponly_secure_samesite(cliente):
    r = jogar(cliente)
    cabecalho = r.headers["set-cookie"].lower()
    assert f"{COOKIE_NAVEGADOR}=" in cabecalho
    assert "httponly" in cabecalho and "secure" in cabecalho and "samesite=lax" in cabecalho


def test_cookie_alterado_e_recusado(cliente):
    jogar(cliente)
    valor = cliente.cookies[COOKIE_NAVEGADOR]
    cliente.cookies.clear()
    cliente.cookies.set(COOKIE_NAVEGADOR, "outro" + valor)  # código trocado, carimbo antigo
    r = jogar(cliente)
    assert r.status_code == 400
    assert r.json()["erro"] == "cookie_invalido"


# --- Teste obrigatório 5: a API recusa resultado vindo do navegador ---------


@pytest.mark.parametrize(
    "campo",
    [
        {"resultado": "sorte_rarissima"},
        {"categoria": "sorte raríssima"},
        {"etapa1": ["tucano", "tucano", "tucano"]},
        {"simbolos": ["tucano"]},
        {"numero_tentativa": 1},
    ],
)
def test_api_recusa_resultado_ou_categoria_do_navegador(cliente, repositorio, relogio, campo):
    r = jogar(cliente, **campo)
    assert r.status_code == 422
    # Nada foi contado: a próxima tentativa válida é a 1ª.
    assert jogar(cliente).json()["numero_tentativa"] == 1


# --- Teste obrigatório 6: tentativas 1, 2, 10, 11 e 21; limite de 100 por IP -


def test_so_a_primeira_tentativa_do_dia_entra_no_historico(cliente, sempre_trio):
    respostas = [jogar(cliente).json() for _ in range(4)]
    assert [r["no_historico"] for r in respostas] == [True, False, False, False]
    assert [r["item_historico"] is not None for r in respostas] == [True, False, False, False]
    assert all(r["textos"]["aviso_limite"] == list(AVISO_LIMITE) for r in respostas)
    assert len(cliente.get("/api/historico").json()["itens"]) == 1


def test_primeira_sem_trio_tambem_entra_no_historico(cliente, monkeypatch):
    rolos = count()
    monkeypatch.setattr(sorteio.secrets, "choice", lambda simbolos: simbolos[next(rolos) % 3])
    assert jogar(cliente).json()["no_historico"] is True
    # A primeira é a que vale: um trio depois dela não entra nem a substitui.
    monkeypatch.setattr(sorteio.secrets, "choice", lambda simbolos: simbolos[0])
    segunda = jogar(cliente).json()
    assert segunda["resultado"] == "sorte_rarissima" and segunda["no_historico"] is False
    itens = cliente.get("/api/historico").json()["itens"]
    assert [i["frase"] for i in itens] == ['Ana está "sem sorte"']


def test_tentativas_10_11_e_21_e_o_captcha(cliente):
    for numero in range(1, 11):
        assert jogar(cliente).json()["numero_tentativa"] == numero

    # 11ª: pede captcha, sem sortear e sem contar (pedir de novo dá o mesmo).
    for _ in range(2):
        r = jogar(cliente)
        assert r.status_code == 403
        assert r.json() == {
            "erro": "captcha_necessario",
            "mensagem": MENSAGENS_DE_ERRO["captcha_necessario"],
            "modo_captcha": "local",
            "chave_site_captcha": None,
        }

    assert jogar(cliente, token_captcha="token-errado").status_code == 403
    assert jogar(cliente, token_captcha="local").json()["numero_tentativa"] == 11

    for numero in range(12, 21):
        assert jogar(cliente).json()["numero_tentativa"] == numero
    assert jogar(cliente).status_code == 403  # 21ª
    assert jogar(cliente, token_captcha="local").json()["numero_tentativa"] == 21


def test_limite_de_100_por_ip_bloqueia_a_101(novo_cliente):
    # Navegadores diferentes no mesmo IP: o limite é do IP.
    for _ in range(100):
        r = jogar(novo_cliente(ip="198.51.100.9"), token_captcha="local")
        assert r.status_code == 200
    r = jogar(novo_cliente(ip="198.51.100.9"), token_captcha="local")
    assert r.status_code == 429
    assert r.json()["mensagem"] == MENSAGENS_DE_ERRO["limite_diario"]
    # Outro IP continua jogando.
    assert jogar(novo_cliente(ip="198.51.100.10")).status_code == 200


def test_captcha_tambem_vale_pela_contagem_do_ip(novo_cliente):
    for _ in range(10):
        assert jogar(novo_cliente(ip="192.0.2.1")).status_code == 200
    # 11ª do IP, mesmo sendo a 1ª deste navegador.
    assert jogar(novo_cliente(ip="192.0.2.1")).status_code == 403


# --- Teste obrigatório 7: requisições simultâneas ---------------------------


def test_reservas_simultaneas_nao_burlam_o_limite(repositorio):
    dia = datetime(2026, 12, 26, tzinfo=FUSO).date()
    expira = datetime(2026, 12, 27, tzinfo=FUSO)
    largada = threading.Barrier(40)
    situacoes = []
    trava = threading.Lock()

    def reservar():
        largada.wait()  # as 40 saem juntas
        reserva = repositorio.reservar_tentativa(dia, "nav", "ip", False, expira)
        with trava:
            situacoes.append(reserva)

    threads = [threading.Thread(target=reservar) for _ in range(40)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    liberadas = [r for r in situacoes if r.situacao is Situacao.LIBERADA]
    assert len(liberadas) == 10  # a 11ª exige captcha, e nenhuma passou junto
    assert sorted(r.numero_navegador for r in liberadas) == list(range(1, 11))


def test_cliques_simultaneos_na_api(cliente, app_de_teste):
    jogar(cliente)  # cria o cookie
    cookie = cliente.cookies[COOKIE_NAVEGADOR]
    largada = threading.Barrier(15)
    codigos = []
    trava = threading.Lock()

    def clicar():
        from fastapi.testclient import TestClient

        with TestClient(app_de_teste, base_url="https://testserver") as c:
            c.cookies.set(COOKIE_NAVEGADOR, cookie)
            largada.wait()
            r = jogar(c)
            with trava:
                codigos.append(r.status_code)

    threads = [threading.Thread(target=clicar) for _ in range(15)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert codigos.count(200) == 9  # 2ª à 10ª
    assert codigos.count(403) == 6


# --- Teste obrigatório 8: virada da meia-noite em America/Sao_Paulo ---------


def test_virada_da_meia_noite_zera_contagens_e_historico(cliente, relogio):
    relogio.momento = datetime(2026, 12, 26, 23, 59, 50, tzinfo=FUSO)
    for numero in range(1, 5):
        assert jogar(cliente).json()["numero_tentativa"] == numero
    assert len(cliente.get("/api/historico").json()["itens"]) == 1

    relogio.momento += timedelta(seconds=15)  # 00:00:05 do dia 27 em São Paulo
    assert len(cliente.get("/api/historico").json()["itens"]) == 0
    r = jogar(cliente).json()
    assert r["numero_tentativa"] == 1
    assert r["no_historico"] is True


def test_dia_segue_sao_paulo_e_nao_utc(cliente, relogio):
    # 02:30 UTC do dia 27 ainda é 23:30 do dia 26 em São Paulo.
    from datetime import timezone

    relogio.momento = datetime(2026, 12, 26, 22, 0, tzinfo=FUSO)
    jogar(cliente)
    relogio.momento = datetime(2026, 12, 27, 2, 30, tzinfo=timezone.utc)
    assert jogar(cliente).json()["numero_tentativa"] == 2


# --- Teste obrigatório 9: apelidos inválidos, com palavrões e com HTML ------


@pytest.mark.parametrize(
    "apelido",
    ["", "a", " a ", "x" * 21, "<script>alert(1)</script>", "<b>Ana</b>", "Ana&Bia", "a@b", "Ana\tBia"],
)
def test_apelido_invalido_e_recusado_sem_contar(cliente, apelido):
    r = jogar(cliente, apelido)
    assert r.status_code == 400
    assert r.json()["mensagem"] == MENSAGENS_DE_ERRO["apelido_invalido"]
    assert jogar(cliente).json()["numero_tentativa"] == 1


@pytest.mark.parametrize("apelido", ["puta", "c4ralho", "f.u.c.k", "Mierda", "Filho da Puta"])
def test_apelido_ofensivo_e_recusado_sem_contar(cliente, apelido):
    r = jogar(cliente, apelido)
    assert r.status_code == 400
    assert r.json() == {
        "erro": "apelido_bloqueado",
        "mensagem": "Este apelido não é permitido. Escolha outro.",
    }
    assert cliente.get("/api/historico").json()["itens"] == []
    assert jogar(cliente).json()["numero_tentativa"] == 1


def test_apelido_e_normalizado(cliente):
    r = jogar(cliente, "  João   da  Silva ").json()
    assert r["textos"]["resultado"][0].startswith("João da Silva, você")


# --- Histórico --------------------------------------------------------------


def test_historico_nao_expoe_identificadores_e_tem_cache_de_10s(novo_cliente):
    for nome in ("Ana", "Bia", "Caio"):
        jogar(novo_cliente(), nome)
    r = novo_cliente().get("/api/historico")
    assert r.headers["cache-control"] == "public, max-age=0, s-maxage=10"
    dados = r.json()
    assert set(dados) == {"agora", "itens"}
    for item in dados["itens"]:
        assert set(item) == {"frase", "resultado", "momento"}
    texto = r.text
    assert "203.0.113.7" not in texto and COOKIE_NAVEGADOR not in texto
    # Do mais recente para o mais antigo.
    assert [i["frase"].split(" ")[0] for i in dados["itens"]] == ["Caio", "Bia", "Ana"]


def test_historico_guarda_so_as_ultimas_20(novo_cliente, relogio):
    for i in range(25):
        relogio.momento += timedelta(seconds=1)
        jogar(novo_cliente(ip=f"10.0.0.{i}"), f"Pessoa{i}")
    itens = novo_cliente().get("/api/historico").json()["itens"]
    assert len(itens) == 20
    assert itens[0]["frase"].startswith("Pessoa24")


# --- Falha do armazenamento (invariante 14) ---------------------------------


class RepositorioQuebrado:
    def reservar_tentativa(self, *a, **k):
        raise ErroDeDados("fora do ar")

    def registrar_no_historico(self, *a, **k):
        raise ErroDeDados("fora do ar")

    def ler_historico(self, *a, **k):
        raise ErroDeDados("fora do ar")


def test_redis_fora_do_ar_responde_amigavel_e_nao_sorteia(cliente, app_de_teste, monkeypatch):
    app_de_teste.dependency_overrides[obter_repositorio] = lambda: RepositorioQuebrado()

    def sorteio_proibido():
        raise AssertionError("não pode sortear com o Redis fora do ar")

    monkeypatch.setattr("src.controllers.tentativas.sortear_tentativa", sorteio_proibido)
    r = jogar(cliente)
    assert r.status_code == 503
    assert r.json() == {"erro": "indisponivel", "mensagem": MENSAGENS_DE_ERRO["indisponivel"]}
    assert cliente.get("/api/historico").status_code == 503


def test_sem_redis_configurado_responde_indisponivel(cliente, app_de_teste):
    from src.config import Config
    from src.controllers.dependencias import obter_config

    del app_de_teste.dependency_overrides[obter_repositorio]
    app_de_teste.dependency_overrides[obter_config] = lambda: Config(
        dados_em_memoria=False,
        captcha_local=False,
        redis_url=None,
        redis_token=None,
        chave_cookie=b"k",
        chave_ip=b"k",
    )
    assert jogar(cliente).status_code == 503


# --- Ordem: sorteio só depois dos limites -----------------------------------


def test_sorteio_so_acontece_depois_de_liberada(cliente, monkeypatch):
    chamadas = []
    original = sorteio.sortear_tentativa

    def contar():
        chamadas.append(1)
        return original()

    monkeypatch.setattr("src.controllers.tentativas.sortear_tentativa", contar)
    for _ in range(10):
        jogar(cliente)
    jogar(cliente)  # 11ª sem captcha
    assert len(chamadas) == 10


# --- Achados da revisão -----------------------------------------------------


def test_giro_recebe_todos_os_simbolos_de_cada_etapa(cliente):
    # Se o giro usasse só os símbolos sorteados, um trio apareceria antes da parada.
    dados = jogar(cliente).json()
    assert [s["id"] for s in dados["simbolos_da_etapa1"]] == list(SIMBOLOS_POR_ETAPA[1])
    assert [s["id"] for s in dados["simbolos_da_etapa2"]] == list(SIMBOLOS_POR_ETAPA[2])


class RepositorioQueFalhaNoHistorico:
    def __init__(self, base):
        self.base = base

    def reservar_tentativa(self, *a, **k):
        return self.base.reservar_tentativa(*a, **k)

    def registrar_no_historico(self, *a, **k):
        raise ErroDeDados("fora do ar")

    def ler_historico(self, *a, **k):
        return self.base.ler_historico(*a, **k)


def test_falha_ao_gravar_historico_responde_indisponivel_com_cookie(
    cliente, app_de_teste, repositorio
):
    app_de_teste.dependency_overrides[obter_repositorio] = lambda: RepositorioQueFalhaNoHistorico(
        repositorio
    )
    r = jogar(cliente)
    assert r.status_code == 503
    assert r.json()["mensagem"] == MENSAGENS_DE_ERRO["indisponivel"]
    assert "registrad" not in r.json()["mensagem"]  # não afirma que nada foi contado
    assert COOKIE_NAVEGADOR in r.headers.get("set-cookie", "")  # o mesmo navegador continua
    app_de_teste.dependency_overrides[obter_repositorio] = lambda: repositorio
    assert jogar(cliente).json()["numero_tentativa"] == 2  # a 1ª ficou contada


# --- Conferência do apelido ao clicar em "Continuar" (7.9) -------------------


def test_conferir_apelido_aceito_nao_conta_tentativa(cliente):
    r = cliente.post("/api/apelido", json={"apelido": "  João   Silva "})
    assert (r.status_code, r.json()) == (200, {"apelido": "João Silva"})
    assert "set-cookie" not in r.headers
    assert cliente.get("/api/historico").json()["itens"] == []
    assert jogar(cliente).json()["numero_tentativa"] == 1


@pytest.mark.parametrize(
    ("apelido", "erro"),
    [("Meu toba", "apelido_bloqueado"), ("a", "apelido_invalido"), ("<b>", "apelido_invalido")],
)
def test_conferir_apelido_recusado(cliente, apelido, erro):
    # As duas rotas dão a mesma resposta: a tela não pode ser o único filtro.
    for r in (cliente.post("/api/apelido", json={"apelido": apelido}), jogar(cliente, apelido)):
        assert r.status_code == 400
        assert r.json() == {"erro": erro, "mensagem": MENSAGENS_DE_ERRO[erro]}


# --- Pedidos feitos para atrapalhar -----------------------------------------


@pytest.mark.parametrize(
    ("caminho", "cabecalhos"),
    [("/api/historico?x=1", {}), ("/api/historico", {"Authorization": "x"})],
)
def test_historico_que_fura_o_cache_e_recusado_sem_ler_o_banco(
    cliente, repositorio, monkeypatch, caminho, cabecalhos
):
    def leitura_proibida(dia):
        raise AssertionError("leu o banco")

    monkeypatch.setattr(repositorio, "ler_historico", leitura_proibida)
    r = cliente.get(caminho, headers=cabecalhos)
    assert r.status_code == 400
    assert r.json()["erro"] == "pedido_invalido"
    assert r.headers["cache-control"] == "no-store"


@pytest.mark.parametrize(
    "corpo",
    [
        '{"apelido": "\\ud800"}',
        '{"apelido": "Ana", "token_captcha": "\\ud800"}',
        '{"apelido": NaN}',
        '{"apelido": "' + "x" * 5000 + '"}',
        "isto não é JSON",
    ],
)
def test_corpo_malformado_recebe_422_sem_repetir_o_que_veio(cliente, corpo):
    r = cliente.post(
        "/api/tentativas", content=corpo.encode(), headers={"Content-Type": "application/json"}
    )
    assert r.status_code == 422
    assert r.json() == {"erro": "pedido_invalido", "mensagem": "Pedido inválido."}
    assert jogar(cliente).json()["numero_tentativa"] == 1
