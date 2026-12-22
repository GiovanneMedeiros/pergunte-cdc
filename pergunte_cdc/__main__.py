"""Uso: python -m pergunte_cdc "a loja pode se recusar a trocar o produto?"
     python -m pergunte_cdc --importar
     python -m pergunte_cdc --responder "quanto tempo tenho para reclamar?"  (usa a API do Gemini)"""
import os
import sys
from pathlib import Path

import pgserver
import psycopg
from fastembed import TextEmbedding
from google import genai

from pergunte_cdc.ambiente import carregar_env
from pergunte_cdc.banco import buscar, indexar
from pergunte_cdc.lei import ler_artigos
from pergunte_cdc.resposta import responder

RAIZ = Path(__file__).resolve().parent.parent
MODELO = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
K = 8  # artigos entregues ao modelo


def carregar_modelo(nome=MODELO):
    modelo = TextEmbedding(nome, cache_dir=str(RAIZ / ".modelos"))
    return lambda textos: list(modelo.embed(textos))


def criar_cliente():
    carregar_env(RAIZ / ".env")
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Falta a chave: crie o arquivo .env com a linha GEMINI_API_KEY=sua-chave")
    return genai.Client()


def abrir_banco():
    return pgserver.get_server(RAIZ / ".pgdata", cleanup_mode="stop")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    embutir = carregar_modelo()
    with psycopg.connect(abrir_banco().get_uri(), autocommit=True) as conn:
        if sys.argv[1] == "--importar":
            artigos = ler_artigos((RAIZ / "dados" / "l8078.html").read_bytes())
            indexar(conn, artigos, embutir)
            print(f"{len(artigos)} artigos importados")
            return
        if sys.argv[1] == "--responder":
            pergunta = " ".join(sys.argv[2:])
            achados = buscar(conn, pergunta, embutir, k=K, modo="hibrida")
            r = responder(pergunta, [(n, t) for n, t, _ in achados], criar_cliente())
            print(r.texto)
            for numero, texto in r.artigos:
                print(f"\n--- Art. {numero}\n{texto}")
            return
        for numero, texto, _ in buscar(conn, " ".join(sys.argv[1:]), embutir, modo="hibrida"):
            print(f"\nArt. {numero}\n{texto[:300]}")


if __name__ == "__main__":
    main()
