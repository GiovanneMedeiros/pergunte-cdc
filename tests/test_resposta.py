import json
from types import SimpleNamespace

import pytest

from pergunte_cdc.resposta import responder


class ClienteFalso:
    def __init__(self, saida, status="completed"):
        self.pedido = None

        def create(**kwargs):
            self.pedido = kwargs
            texto = json.dumps(saida) if saida else ""
            return SimpleNamespace(status=status, output_text=texto, usage=None)

        self.interactions = SimpleNamespace(create=create)


def saida(artigos, resposta="pode", encontrado=True):
    return {"encontrado": encontrado, "resposta": resposta, "artigos": artigos}


ARTIGOS = [("18", "Art. 18. texto do dezoito"), ("26", "Art. 26. texto do prazo")]


def test_descarta_citacao_de_artigo_que_nao_foi_consultado():
    r = responder("pergunta", ARTIGOS, ClienteFalso(saida(["18", "999"])))
    assert r.artigos == [("18", "Art. 18. texto do dezoito")]


def test_sem_citacao_valida_nao_afirma_nada():
    r = responder("pergunta", ARTIGOS, ClienteFalso(saida(["999"], "inventei")))
    assert not r.encontrado and "inventei" not in r.texto


def test_interrupcao_vira_erro():
    with pytest.raises(RuntimeError):
        responder("pergunta", ARTIGOS, ClienteFalso(None, status="incomplete"))


def test_envia_os_artigos_e_a_pergunta_sem_guardar_no_google():
    cliente = ClienteFalso(saida([], "", False))
    responder("qual o prazo?", ARTIGOS, cliente)
    assert "texto do prazo" in cliente.pedido["system_instruction"]
    assert cliente.pedido["input"] == "qual o prazo?"
    assert cliente.pedido["store"] is False
