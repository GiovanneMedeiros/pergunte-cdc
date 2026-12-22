"""Lê o arquivo .env (fora do Git), onde fica a chave da API."""
import os
from pathlib import Path


def carregar_env(arquivo):
    arquivo = Path(arquivo)
    if not arquivo.exists():
        return
    for linha in arquivo.read_text().splitlines():
        nome, separador, valor = linha.strip().partition("=")
        if separador and not nome.startswith("#"):
            os.environ.setdefault(nome.strip(), valor.strip().strip("\"'"))
