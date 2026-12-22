"""Uso: python -m pergunte_cdc.servidor  (depois abra http://localhost:8000)"""
import os
from threading import Lock

import psycopg
import uvicorn
from fastapi.staticfiles import StaticFiles

from pergunte_cdc.__main__ import RAIZ, K, abrir_banco, carregar_modelo, criar_cliente
from pergunte_cdc.api import criar_app
from pergunte_cdc.banco import buscar
from pergunte_cdc.resposta import responder


def main():
    cliente = criar_cliente()
    embutir = carregar_modelo()
    url = abrir_banco().get_uri()
    trava = Lock()  # o modelo de busca é usado por um pedido de cada vez

    def perguntar(pergunta):
        with trava, psycopg.connect(url, autocommit=True) as conn:
            achados = buscar(conn, pergunta, embutir, k=K, modo="hibrida")
        return responder(pergunta, [(n, t) for n, t, _ in achados], cliente)

    app = criar_app(perguntar, por_dia=int(os.environ.get("PERGUNTE_POR_DIA", "200")))
    pagina = RAIZ / "web" / "dist"
    if pagina.exists():
        app.mount("/", StaticFiles(directory=pagina, html=True))
    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
