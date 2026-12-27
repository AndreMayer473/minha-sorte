"""Testes de fumaça da fase 1: a aplicação carrega e respeita a estrutura."""

from fastapi import FastAPI
from starlette.routing import Mount

from src.main import app


def test_app_e_uma_instancia_do_fastapi():
    assert isinstance(app, FastAPI)


def test_public_nao_e_montada_no_fastapi():
    # Invariante 18: a Vercel serve public/ direto; nada de app.mount().
    assert not any(isinstance(rota, Mount) for rota in app.routes)
