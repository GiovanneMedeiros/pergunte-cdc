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


def test_atras_de_proxy_o_limite_vale_por_pessoa():
    c = cliente(por_minuto=1, atras_de_proxy=True)

    def de(ip):
        return c.post("/api/perguntar", json={"pergunta": "posso devolver?"}, headers={"X-Forwarded-For": f"{ip}, 10.0.0.1"})

    assert [de("1.1.1.1").status_code, de("2.2.2.2").status_code, de("1.1.1.1").status_code] == [200, 200, 429]


def test_sem_proxy_o_cabecalho_e_ignorado():
    c = cliente(por_minuto=1)
    respostas = [
        c.post("/api/perguntar", json={"pergunta": "posso devolver?"}, headers={"X-Forwarded-For": ip}).status_code
        for ip in ("1.1.1.1", "2.2.2.2")
    ]
    assert respostas == [200, 429]
