#!/usr/bin/env python3
"""Segunda escuta de trechos duvidosos de uma transcrição.

Recorta o áudio em volta de cada carimbo e transcreve o recorte isolado com
dois modelos do whisper.cpp (large-v3-turbo e medium). Onde os dois concordam,
a leitura é forte; onde discordam, o ponto fica para ouvir.

Uso:
  python3 segunda_escuta.py VIDEO CARIMBOS.txt SAIDA.md [--idioma en] [--antes 4] [--depois 16]

CARIMBOS.txt: uma linha por dúvida, "h:mm:ss | rótulo livre".
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

MODELOS = Path.home() / "Experimentos/whisper-transcription/whisper-cpp-models"
CLI = "/opt/homebrew/bin/whisper-cli"


def segundos(carimbo):
    partes = [int(p) for p in carimbo.strip().split(":")]
    while len(partes) < 3:
        partes.insert(0, 0)
    h, m, s = partes
    return h * 3600 + m * 60 + s


def transcrever(wav, modelo, idioma):
    r = subprocess.run(
        [CLI, "-m", str(MODELOS / f"ggml-{modelo}.bin"), "-f", wav, "-l", idioma, "-nt", "-np"],
        capture_output=True, text=True)
    return " ".join(r.stdout.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("carimbos")
    ap.add_argument("saida")
    ap.add_argument("--idioma", default="en")
    ap.add_argument("--antes", type=int, default=4)
    ap.add_argument("--depois", type=int, default=16)
    a = ap.parse_args()

    linhas = [l for l in Path(a.carimbos).read_text().splitlines() if l.strip()]
    out = ["# Segunda escuta\n", f"Vídeo: `{a.video}`. Recorte de {a.antes}s antes a {a.depois}s depois de cada carimbo, transcrito isolado por dois modelos.\n"]
    with tempfile.TemporaryDirectory() as tmp:
        for i, linha in enumerate(linhas, 1):
            carimbo, _, rotulo = linha.partition("|")
            ini = max(0, segundos(carimbo) - a.antes)
            wav = f"{tmp}/c{i}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ini), "-t", str(a.antes + a.depois),
                            "-i", a.video, "-ac", "1", "-ar", "16000", wav], check=True)
            turbo = transcrever(wav, "large-v3-turbo", a.idioma)
            medium = transcrever(wav, "medium", a.idioma)
            out.append(f"\n## {i}. {carimbo.strip()} — {rotulo.strip()}\n\n- turbo: {turbo}\n- medium: {medium}\n")
            print(f"{i}/{len(linhas)} {carimbo.strip()}", flush=True)
    Path(a.saida).write_text("".join(out))


if __name__ == "__main__":
    main()
