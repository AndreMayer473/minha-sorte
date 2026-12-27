"""Roda o site inteiro no seu PC: API + páginas de public/.

Uso (PowerShell, na raiz do projeto):
    .\\.venv\\Scripts\\python.exe ferramentas\\servidor_local.py
e abra http://127.0.0.1:8000

Só para desenvolvimento:
- dados em memória (somem ao fechar o servidor);
- captcha local (o botão "Confirmar" da tela substitui o Turnstile).
  Para ver o widget de verdade, com as chaves de teste públicas da Cloudflare:
  $env:MINHA_SORTE_CAPTCHA = "turnstile" antes de rodar;
- chaves de desenvolvimento, que não servem para a Vercel;
- public/ montada aqui, porque no PC não existe a CDN da Vercel. O app de
  produção (src/main.py) continua sem app.mount() (invariante 18).
"""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

os.environ.setdefault("MINHA_SORTE_DADOS", "memoria")
os.environ.setdefault("MINHA_SORTE_CAPTCHA", "local")
os.environ.setdefault("CHAVE_COOKIE", "chave-local-so-para-desenvolvimento")
os.environ.setdefault("CHAVE_HMAC_IP", "outra-chave-local-so-para-desenvolvimento")

# Chaves de teste da documentação do Turnstile: sempre aprovam, em qualquer endereço.
os.environ.setdefault("TURNSTILE_CHAVE_SITE", "1x00000000000000000000AA")
os.environ.setdefault("TURNSTILE_CHAVE_SECRETA", "1x0000000000000000000000000000000AA")

import uvicorn  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from src.main import app  # noqa: E402

app.mount("/", StaticFiles(directory=RAIZ / "public", html=True), name="public")

if __name__ == "__main__":
    # flush=True: mostra a mensagem na hora (sem isso ela fica presa no buffer).
    # 127.0.0.1 em vez de "localhost": o navegador pode tentar "localhost" pelo
    # IPv6 (::1), onde este servidor não escuta.
    print("Minha Sorte rodando. Abra http://127.0.0.1:8000  (Ctrl+C para parar)", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")
