"""Guarda os trechos no PostgreSQL e busca por proximidade de significado."""
import numpy as np
from pgvector.psycopg import register_vector

from pergunte_cdc.lei import trechos


def indexar(conn, artigos, embutir):
    conn.execute("create extension if not exists vector")
    register_vector(conn)
    with conn.transaction():
        conn.execute("drop table if exists trechos, artigos")
        conn.execute("create table artigos (numero text primary key, texto text not null)")
        dimensao = len(embutir(["x"])[0])
        conn.execute(
            f"create table trechos (artigo text not null references artigos, vetor vector({dimensao}) not null)"
        )
        for artigo in artigos:
            conn.execute("insert into artigos values (%s, %s)", (artigo.numero, "\n".join(artigo.partes)))
            for vetor in embutir(trechos(artigo)):
                conn.execute("insert into trechos values (%s, %s)", (artigo.numero, np.array(vetor)))


def buscar(conn, pergunta, embutir, k=5, modo="vetores"):
    """Devolve (número, texto, nota) dos k melhores artigos.

    "vetores" busca por significado; "hibrida" junta a isso a busca por palavras
    (fusão pela posição em cada lista).
    """
    register_vector(conn)
    vetor = np.array(embutir([pergunta])[0])
    por_vetor = conn.execute(
        """select a.numero, a.texto, max(1 - (t.vetor <=> %s)) as nota
           from trechos t join artigos a on a.numero = t.artigo
           group by a.numero order by nota desc""",
        (vetor,),
    ).fetchall()
    if modo == "vetores":
        return por_vetor[:k]
    # qualquer palavra da pergunta vale; o ranking favorece quem tem mais
    por_palavra = conn.execute(
        """with q as (select replace(plainto_tsquery('portuguese', %s)::text, '&', '|')::tsquery as q)
           select numero from artigos, q
           where to_tsvector('portuguese', texto) @@ q.q
           order by ts_rank(to_tsvector('portuguese', texto), q.q, 1) desc""",
        (pergunta,),
    ).fetchall()
    notas = {}
    for lista in ([n for n, _, _ in por_vetor], [n for (n,) in por_palavra]):
        for posicao, numero in enumerate(lista):
            notas[numero] = notas.get(numero, 0) + 1 / (60 + posicao)
    textos = {n: t for n, t, _ in por_vetor}
    melhores = sorted(notas, key=notas.get, reverse=True)[:k]
    return [(n, textos[n], notas[n]) for n in melhores]
