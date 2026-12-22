"""Separa o texto oficial da Lei 8.078/1990 em artigos e trechos."""
import re
from dataclasses import dataclass

from bs4 import BeautifulSoup

ARTIGO = re.compile(r"^Art\.\s*(\d+(?:-[A-Z])?)")
TITULO = re.compile(r"^(t[íi]tulo|cap[íi]tulo|se[çc][ãa]o)\b", re.IGNORECASE)
# anotações do Planalto sobre alterações, que não fazem parte da lei
NOTA = re.compile(r"\s*\((?:Redação|Incluíd|Vide|Vigência|Renumerad|Revogad)[^()]*(?:\([^()]*\))?[^()]*\)")


@dataclass
class Artigo:
    numero: str
    partes: list  # caput, parágrafos, incisos e alíneas


def ler_artigos(html: bytes) -> list:
    sopa = BeautifulSoup(html, "html.parser", from_encoding="cp1252")
    for tag in sopa(["strike", "s", "del", "script", "style"]):
        tag.decompose()  # texto revogado aparece tachado
    artigos = []
    for p in sopa.find_all("p"):
        linha = NOTA.sub("", " ".join(p.get_text().split())).strip()
        if linha.startswith("Brasília,"):
            break
        if not linha or TITULO.match(linha) or linha.isupper():
            continue
        if achado := ARTIGO.match(linha):
            artigos.append(Artigo(achado.group(1), [linha]))
        elif artigos:
            artigos[-1].partes.append(linha)
    return [a for a in artigos if not re.search(r"^Art\.\s*\S+\s*\(?Vetado\)?\.?$", " ".join(a.partes), re.IGNORECASE)]


def trechos(artigo: Artigo) -> list:
    """Um trecho por parte: o modelo corta textos longos."""
    caput, *resto = artigo.partes
    return [caput] + [f"{parte} — {caput}" for parte in resto if "(Vetado)" not in parte]
