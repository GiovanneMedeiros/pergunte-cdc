"""O que o servidor e a linha de comando têm em comum, sem dependências pesadas."""
import os
import sys
from pathlib import Path

from google import genai

from pergunte_cdc.ambiente import carregar_env

RAIZ = Path(__file__).resolve().parent.parent


def criar_cliente():
    carregar_env(RAIZ / ".env")
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Falta a chave: defina GEMINI_API_KEY (no computador, no arquivo .env)")
    return genai.Client()
