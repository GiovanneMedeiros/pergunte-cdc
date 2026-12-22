import subprocess
import sys

from pergunte_cdc.servidor import carregar_lei


def test_lei_inteira_e_carregada():
    lei = dict(carregar_lei())
    assert len(lei) == 118 and "7 dias" in lei["49"]


def test_servidor_nao_depende_da_busca():
    """No Render só há memória para o servidor leve."""
    codigo = (
        "import sys, pergunte_cdc.servidor;"
        "print([m for m in ('fastembed', 'pgserver', 'psycopg', 'onnxruntime') if m in sys.modules])"
    )
    assert subprocess.check_output([sys.executable, "-c", codigo], text=True).strip() == "[]"
