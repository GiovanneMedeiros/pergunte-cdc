from pergunte_cdc.lei import ler_artigos, trechos

HTML = """<p>O PRESIDENTE DA REPÚBLICA</p><p>CAPÍTULO I Gerais</p>
<p>Art. 1° Primeiro artigo. (Redação dada pela Lei nº 1)</p><p><strike>Art. 1º Texto antigo.</strike></p>
<p>I - um inciso;</p><p>CAPÍTULO VI-A</p><p>DA PREVENÇÃO</p>
<p>Art. 42-A. Segundo.</p><p>"Art. 15. Citação de outra lei".</p>
<p>Art. 43. (Vetado).</p><p>Brasília, 11 de setembro</p><p>FERNANDO</p>""".encode("cp1252")


def test_separa_artigos():
    a = ler_artigos(HTML)
    assert [x.numero for x in a] == ["1", "42-A"]
    assert a[0].partes == ["Art. 1° Primeiro artigo.", "I - um inciso;"]
    assert a[1].partes == ["Art. 42-A. Segundo.", '"Art. 15. Citação de outra lei".']


def test_cada_parte_vira_um_trecho_com_contexto():
    assert trechos(ler_artigos(HTML)[0]) == [
        "Art. 1° Primeiro artigo.",
        "I - um inciso; — Art. 1° Primeiro artigo.",
    ]
