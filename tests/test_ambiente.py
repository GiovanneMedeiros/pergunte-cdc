import os

from pergunte_cdc.ambiente import carregar_env


def test_le_o_arquivo_sem_sobrescrever_o_terminal(tmp_path, monkeypatch):
    monkeypatch.setenv("JA_TEM", "terminal")
    monkeypatch.delenv("NOVA", raising=False)
    (tmp_path / ".env").write_text('# comentario\nNOVA="abc"\nJA_TEM=arquivo\n')
    carregar_env(tmp_path / ".env")
    assert os.environ["NOVA"] == "abc" and os.environ["JA_TEM"] == "terminal"
    carregar_env(tmp_path / "nao-existe")
