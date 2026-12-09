#!/usr/bin/env python3
"""Reatribui falantes numa transcrição do TranscribeVideo sem tocar no texto.

Gera um arquivo novo a partir da transcrição e de uma lista de operações em JSON:

  {"op": "inserir", "carimbo": "1:43:26", "texto": "Thank you", "falante": "DAVID (PLATEIA)"}
      abre bloco novo do falante na linha do carimbo, a partir do trecho "texto"
      (se o trecho não estiver no começo da linha, a linha é partida e o carimbo repetido)
  {"op": "mover", "de": "0:16:17", "carimbo": "0:16:17", "texto": "I don't think"}
      tira o marcador que abre a primeira linha do carimbo "de" e o recoloca no ponto indicado

Travas: o texto (palavras fora de marcador e carimbo) tem que sair idêntico, na mesma ordem,
e todo carimbo original tem que continuar presente. Se falhar, nada é gravado.

Uso: python3 reatribuir_falantes.py ENTRADA.md OPERACOES.json SAIDA.md
"""
import json
import re
import sys
from pathlib import Path

CARIMBO = re.compile(r"^`\[(\d+:\d{2}:\d{2})\]` ?")
MARCADOR = re.compile(r"^\*\*[^*]+\*\*$")


def palavras(linhas):
    out = []
    for l in linhas:
        if MARCADOR.match(l.strip()):
            continue
        out.extend(CARIMBO.sub("", l).split())
    return out


def carimbos(linhas):
    return sorted(m.group(1) for l in linhas if (m := CARIMBO.match(l)))


def achar(linhas, carimbo, texto=None):
    for i, l in enumerate(linhas):
        m = CARIMBO.match(l)
        if m and m.group(1) == carimbo and (texto is None or texto in l):
            return i
    raise SystemExit(f"não achei a linha {carimbo} com {texto!r}")


def partir(linhas, i, texto):
    """Garante que o trecho comece uma linha; devolve o índice dessa linha."""
    l = linhas[i]
    m = CARIMBO.match(l)
    corpo = l[m.end():]
    if texto is None or corpo.startswith(texto):
        return i
    pos = corpo.index(texto)
    antes, depois = corpo[:pos].rstrip(), corpo[pos:]
    prefixo = f"`[{m.group(1)}]` "
    linhas[i:i + 1] = [prefixo + antes, "", prefixo + depois]
    return i + 2


def marcador_antes(linhas, i):
    j = i - 1
    while j >= 0 and not linhas[j].strip():
        j -= 1
    return j if j >= 0 and MARCADOR.match(linhas[j].strip()) else None


def inserir(linhas, i, falante):
    linhas[i:i] = [f"**{falante}**", ""]
    if i > 0 and linhas[i - 1].strip():
        linhas[i:i] = [""]


def main():
    entrada, ops_path, saida = sys.argv[1:4]
    original = Path(entrada).read_text().split("\n")
    linhas = list(original)
    for op in json.loads(Path(ops_path).read_text()):
        if op["op"] == "mover":
            k = achar(linhas, op["de"])
            j = marcador_antes(linhas, k)
            if j is None:
                raise SystemExit(f"a linha {op['de']} não abre bloco")
            falante = linhas[j].strip().strip("*")
            del linhas[j:k]
            i = partir(linhas, achar(linhas, op["carimbo"], op.get("texto")), op.get("texto"))
            inserir(linhas, i, falante)
        elif op["op"] == "inserir":
            i = partir(linhas, achar(linhas, op["carimbo"], op.get("texto")), op.get("texto"))
            inserir(linhas, i, op["falante"])
        else:
            raise SystemExit(f"operação desconhecida: {op}")

    if palavras(linhas) != palavras(original):
        raise SystemExit("TRAVA: o texto mudou. Nada gravado.")
    if not set(carimbos(original)) <= set(carimbos(linhas)):
        raise SystemExit("TRAVA: sumiu carimbo. Nada gravado.")
    Path(saida).write_text("\n".join(linhas))
    print(f"ok: {len(palavras(linhas))} palavras iguais, carimbos preservados, "
          f"{sum(1 for l in linhas if MARCADOR.match(l.strip()))} blocos")


if __name__ == "__main__":
    main()
