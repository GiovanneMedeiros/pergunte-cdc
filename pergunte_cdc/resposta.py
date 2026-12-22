"""Responde com o Gemini usando só os artigos recebidos, e confere as citações."""
import os
from dataclasses import dataclass

from pydantic import BaseModel

MODELO_GEMINI = os.environ.get("PERGUNTE_MODELO", "gemini-3.5-flash-lite")
NAO_SEI = "Não encontrei no Código de Defesa do Consumidor uma resposta para essa pergunta."
INSTRUCOES = """Você explica a Lei 8.078/1990 (Código de Defesa do Consumidor) para quem não é da área.
Responda em português simples, em no máximo três parágrafos curtos, usando apenas os artigos abaixo.
Em "artigos", liste só os números dos artigos em que a resposta se apoia, como "18" ou "54-A".
Se os artigos não tratarem do assunto da pergunta, use encontrado=false e não responda por conta própria.

"""


class Saida(BaseModel):
    encontrado: bool
    resposta: str
    artigos: list[str]


@dataclass
class Resposta:
    encontrado: bool
    texto: str
    artigos: list  # (número, texto) de cada artigo citado
    uso: object = None


def responder(pergunta, artigos, cliente):
    """artigos: lista de (número, texto) que o modelo pode consultar."""
    lei = "\n\n".join(texto for _, texto in artigos)
    retorno = cliente.interactions.create(
        model=MODELO_GEMINI,
        system_instruction=INSTRUCOES + lei,
        input=pergunta,
        response_format={"type": "text", "mime_type": "application/json", "schema": Saida.model_json_schema()},
        store=False,  # não guardar a conversa no servidor
        timeout=45,  # sem isto a página fica esperando para sempre
    )
    if retorno.status != "completed" or not retorno.output_text:
        raise RuntimeError(f"O modelo não concluiu a resposta: {retorno.status}")
    saida = Saida.model_validate_json(retorno.output_text)
    consultados = dict(artigos)
    citados = [(n, consultados[n]) for n in dict.fromkeys(saida.artigos) if n in consultados]
    if not saida.encontrado or not citados:
        return Resposta(False, NAO_SEI, [], retorno.usage)
    return Resposta(True, saida.resposta, citados, retorno.usage)
