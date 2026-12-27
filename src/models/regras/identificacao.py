"""Identificação do navegador e do IP sem guardar dado pessoal (invariantes 9 e 10).

- Navegador: um código aleatório guardado num cookie assinado. A assinatura é
  um HMAC (um "carimbo" calculado com uma chave secreta): quem altera o cookie
  não consegue refazer o carimbo, e o cookie é recusado.
- Captcha da entrada: outro carimbo prova que este navegador confirmou o
  captcha neste dia. Copiado para outro navegador ou outro dia, não confere.
- IP: nunca é guardado. Guarda-se o HMAC do IP junto com a data, que não dá
  para reverter e muda a cada dia.
"""

import base64
import hashlib
import hmac
import ipaddress
import secrets
from datetime import date


def novo_codigo_navegador() -> str:
    return secrets.token_urlsafe(16)  # letras, números, "-" e "_"; nunca "."


def _carimbo(codigo: str, chave: bytes) -> str:
    digest = hmac.new(chave, codigo.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def assinar(codigo: str, chave: bytes) -> str:
    return f"{codigo}.{_carimbo(codigo, chave)}"


def verificar(valor: str, chave: bytes) -> str | None:
    """O código do navegador, se a assinatura confere; senão None."""
    codigo, ponto, carimbo = valor.rpartition(".")
    # O código nunca tem ponto. Aceitar um com ponto deixaria a prova do captcha
    # (`provar_captcha`) passar por cookie de navegador.
    if not ponto or not codigo or "." in codigo:
        return None
    # compare_digest compara em tempo constante, para não vazar pela demora
    # quantos caracteres do carimbo estavam certos.
    # Em bytes: com texto não ASCII (cookie adulterado) o compare_digest de str dá erro.
    if not hmac.compare_digest(carimbo.encode(), _carimbo(codigo, chave).encode()):
        return None
    return codigo


def provar_captcha(codigo: str, dia: date, chave: bytes) -> str:
    """A prova de que o navegador `codigo` confirmou o captcha no dia `dia`."""
    return _carimbo(f"captcha.{dia.isoformat()}.{codigo}", chave)


def captcha_provado(prova: str, codigo: str, dia: date, chave: bytes) -> bool:
    return hmac.compare_digest(prova.encode(), provar_captcha(codigo, dia, chave).encode())


def _origem(ip: str) -> str:
    """O que conta como "o mesmo IP".

    No IPv4 é o endereço. No IPv6 é o bloco /64 (a primeira metade), que é o
    que uma casa costuma receber: com o endereço inteiro, trocar de endereço
    dentro de casa zeraria a contagem.
    """
    try:
        endereco = ipaddress.ip_address(ip)
    except ValueError:
        return ip
    if endereco.version == 4:
        return str(endereco)
    if endereco.ipv4_mapped:  # "::ffff:1.2.3.4" é um IPv4 escrito como IPv6
        return str(endereco.ipv4_mapped)
    return str(ipaddress.IPv6Address(int(endereco) >> 64 << 64))


def hash_do_ip(ip: str, dia: date, chave: bytes) -> str:
    mensagem = f"{dia.isoformat()}|{_origem(ip)}".encode()
    return hmac.new(chave, mensagem, hashlib.sha256).hexdigest()
