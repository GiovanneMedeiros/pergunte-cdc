"""API: recebe a pergunta, aplica os limites de uso e devolve a resposta."""
import logging
import time

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

log = logging.getLogger(__name__)


class Pergunta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    pergunta: str = Field(min_length=3, max_length=500)


def criar_app(perguntar, por_minuto=5, por_dia=200, agora=time.time, atras_de_proxy=False):
    """perguntar(texto) -> Resposta. Os contadores ficam na memória de um único processo."""
    app = FastAPI(title="Pergunte ao Código do Consumidor")
    recentes = {}  # endereço -> horários do último minuto
    hoje = [None, 0]  # dia, total

    @app.post("/api/perguntar")
    def rota(corpo: Pergunta, pedido: Request):
        instante = agora()
        dia = int(instante // 86400)
        if hoje[0] != dia:
            hoje[:] = [dia, 0]
            recentes.clear()
        quem = pedido.client.host if pedido.client else "?"
        if atras_de_proxy:
            # o primeiro endereço pode ser forjado; o teto diário continua valendo
            quem = pedido.headers.get("x-forwarded-for", quem).split(",")[0].strip()
        lista = [t for t in recentes.get(quem, []) if instante - t < 60]
        if len(lista) >= por_minuto:
            raise HTTPException(429, "Muitas perguntas seguidas. Espere um minuto.")
        if hoje[1] >= por_dia:
            raise HTTPException(429, "O limite gratuito de hoje acabou. Volte amanhã.")
        recentes[quem] = lista + [instante]
        hoje[1] += 1
        try:
            r = perguntar(corpo.pergunta)
        except Exception:
            log.exception("falha ao responder")
            raise HTTPException(503, "A IA não respondeu agora. Tente de novo em instantes.") from None
        return {
            "encontrado": r.encontrado,
            "resposta": r.texto,
            "artigos": [{"numero": n, "texto": t} for n, t in r.artigos],
        }

    return app
