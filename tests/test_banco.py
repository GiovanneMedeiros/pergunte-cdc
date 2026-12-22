import pgserver
import psycopg
import pytest

from pergunte_cdc.banco import buscar, indexar
from pergunte_cdc.lei import Artigo


def embutir(textos):
    """Vetor falso: uma posição por assunto."""
    return [[float("troca" in t), float("cobrança" in t), 0.1] + [0.0] * 381 for t in textos]


@pytest.fixture
def conn(tmp_path):
    servidor = pgserver.get_server(tmp_path, cleanup_mode="stop")
    with psycopg.connect(servidor.get_uri(), autocommit=True) as c:
        yield c
    servidor.cleanup()


def test_busca_devolve_cada_artigo_uma_vez(conn):
    artigos = [
        Artigo("18", ["Art. 18. troca do produto", "§ 1° troca em 30 dias"]),
        Artigo("42", ["Art. 42. cobrança de dívida"]),
    ]
    indexar(conn, artigos, embutir)
    indexar(conn, artigos, embutir)  # importar de novo não duplica
    achados = buscar(conn, "quero troca", embutir, k=5)
    assert [n for n, _, _ in achados] == ["18", "42"]
    assert "§ 1°" in achados[0][1]
