from fastapi.testclient import TestClient

from pergunte_cdc.api import criar_app
from pergunte_cdc.resposta import Resposta


def cliente(perguntar=None, **limites):
    perguntar = perguntar or (lambda p: Resposta(True, "pode", [("49", "Art. 49. texto")]))
    return TestClient(criar_app(perguntar, **limites))


def enviar(c, pergunta="posso devolver?"):
    return c.post("/api/perguntar", json={"pergunta": pergunta})


def test_responde_com_artigos():
    assert enviar(cliente()).json() == {
        "encontrado": True, "resposta": "pode",
        "artigos": [{"numero": "49", "texto": "Art. 49. texto"}],
    }


def test_recusa_pergunta_vazia_ou_enorme():
    c = cliente()
    assert enviar(c, "   ").status_code == 422
    assert enviar(c, "a" * 501).status_code == 422


def test_limite_por_minuto_e_liberacao():
    relogio = [1000.0]
    c = cliente(por_minuto=2, agora=lambda: relogio[0])
    assert [enviar(c).status_code for _ in range(3)] == [200, 200, 429]
    relogio[0] += 61
    assert enviar(c).status_code == 200


def test_teto_diario():
    c = cliente(por_dia=1)
    assert [enviar(c).status_code for _ in range(2)] == [200, 429]


def test_falha_da_ia_vira_mensagem_sem_detalhes():
    def quebra(p):
        raise RuntimeError("chave secreta abc")

    r = enviar(cliente(quebra))
    assert r.status_code == 503 and "abc" not in r.text
