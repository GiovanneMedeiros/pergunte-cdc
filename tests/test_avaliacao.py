import csv

from pergunte_cdc.avaliacao import RAIZ, medir
from pergunte_cdc.lei import ler_artigos


def test_medir_conta_primeiro_lugar_e_top5():
    casos = [{"artigos": "1"}, {"artigos": "9 2"}, {"artigos": "7"}, {"artigos": ""}]
    achados = [["1", "2"], ["1", "2"], ["1", "2"], ["1"]]
    assert medir(casos, achados) == {"total": 3, "primeiro": 1, "top5": 2}


def test_gabarito_so_cita_artigos_que_existem():
    existentes = {a.numero for a in ler_artigos((RAIZ / "dados" / "l8078.html").read_bytes())}
    with open(RAIZ / "avaliacao" / "gabarito.csv") as f:
        for caso in csv.DictReader(f):
            assert set(caso["artigos"].split()) <= existentes, caso["pergunta"]
