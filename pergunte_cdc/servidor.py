"""Uso: python -m pergunte_cdc.servidor  (depois abra http://localhost:8000)

A lei inteira vai em cada pergunta: acertou mais que a busca na avaliação e cabe em um servidor pequeno."""
import os

import uvicorn
from fastapi.staticfiles import StaticFiles

from pergunte_cdc.api import criar_app
from pergunte_cdc.config import RAIZ, criar_cliente
from pergunte_cdc.lei import ler_artigos
from pergunte_cdc.resposta import responder


def carregar_lei():
    artigos = ler_artigos((RAIZ / "dados" / "l8078.html").read_bytes())
    return [(a.numero, "\n".join(a.partes)) for a in artigos]


def main():
    cliente = criar_cliente()
    lei = carregar_lei()
    porta = os.environ.get("PORT")  # definida pela hospedagem

    app = criar_app(
        lambda pergunta: responder(pergunta, lei, cliente),
        por_dia=int(os.environ.get("PERGUNTE_POR_DIA", "200")),
        atras_de_proxy=bool(porta),
    )
    pagina = RAIZ / "web" / "dist"
    if pagina.exists():
        app.mount("/", StaticFiles(directory=pagina, html=True))
    uvicorn.run(app, host="0.0.0.0" if porta else "127.0.0.1", port=int(porta or 8000))


if __name__ == "__main__":
    main()
