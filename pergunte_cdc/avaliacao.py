"""Uso: python -m pergunte_cdc.avaliacao [vetores|hibrida] [modelo]
     python -m pergunte_cdc.avaliacao respostas   (usa a API do Gemini)"""
import csv
import json
import os
import sys
import time
from functools import partial

import psycopg

from pergunte_cdc.__main__ import (
    MODELO,
    RAIZ,
    K,
    abrir_banco,
    carregar_modelo,
    criar_cliente,
)
from pergunte_cdc.banco import buscar, indexar
from pergunte_cdc.lei import ler_artigos
from pergunte_cdc.resposta import MODELO_GEMINI, Resposta, responder

PAUSA = float(os.environ.get("PERGUNTE_PAUSA", "7"))  # segundos entre chamadas, por causa do limite grátis


def medir(casos, achados):
    """Só perguntas com resposta na lei; acerto se algum artigo esperado veio."""
    pares = [(set(c["artigos"].split()), a) for c, a in zip(casos, achados) if c["artigos"]]
    return {
        "total": len(pares),
        "primeiro": sum(bool(esperado & set(a[:1])) for esperado, a in pares),
        "top5": sum(bool(esperado & set(a[:5])) for esperado, a in pares),
    }


def medir_respostas(casos, respostas):
    dentro = [(set(c["artigos"].split()), r) for c, r in zip(casos, respostas) if c["artigos"]]
    fora = [r for c, r in zip(casos, respostas) if not c["artigos"]]
    return {
        "citou_certo": f"{sum(bool(e & {n for n, _ in r.artigos}) for e, r in dentro)}/{len(dentro)}",
        "recusou_certo": f"{sum(not r.encontrado for r in fora)}/{len(fora)}",
    }


def com_cache(chave, gerar):
    """Guarda cada resposta: se o limite grátis acabar, rodar de novo continua de onde parou."""
    arquivo = RAIZ / "avaliacao" / "respostas.json"
    salvas = json.loads(arquivo.read_text()) if arquivo.exists() else {}
    if chave not in salvas:
        r = gerar()
        salvas[chave] = {"encontrado": r.encontrado, "texto": r.texto, "artigos": r.artigos}
        arquivo.write_text(json.dumps(salvas, ensure_ascii=False, indent=1))
        time.sleep(PAUSA)
    return Resposta(**salvas[chave])


def avaliar_respostas(conn, casos, embutir, lei_inteira):
    """Compara as duas abordagens: só os artigos buscados ou a lei toda."""
    cliente = criar_cliente()
    for nome in ("busca", "lei inteira"):
        respostas = []
        for c in casos:
            if nome == "busca":
                achados = buscar(conn, c["pergunta"], embutir, k=K, modo="hibrida")
                artigos = [(n, t) for n, t, _ in achados]
            else:
                artigos = lei_inteira
            chave = f"{MODELO_GEMINI}|{nome}|{c['pergunta']}"
            respostas.append(com_cache(chave, partial(responder, c["pergunta"], artigos, cliente)))
        print(nome, medir_respostas(casos, respostas))


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "hibrida"
    modelo = sys.argv[2] if len(sys.argv) > 2 else MODELO
    with open(RAIZ / "avaliacao" / "gabarito.csv") as f:
        casos = list(csv.DictReader(f))
    if modo == "respostas":
        modelo = MODELO
    embutir = carregar_modelo(modelo)
    with psycopg.connect(abrir_banco().get_uri(), autocommit=True) as conn:
        artigos = ler_artigos((RAIZ / "dados" / "l8078.html").read_bytes())
        indexar(conn, artigos, embutir)
        if modo == "respostas":
            avaliar_respostas(conn, casos, embutir, [(a.numero, "\n".join(a.partes)) for a in artigos])
            return
        for grupo in ("escolha", "teste"):
            lote = [c for c in casos if c["grupo"] == grupo]
            achados = [[n for n, _, _ in buscar(conn, c["pergunta"], embutir, modo=modo)] for c in lote]
            print(modo, modelo.split("/")[-1], grupo, medir(lote, achados))


if __name__ == "__main__":
    main()
