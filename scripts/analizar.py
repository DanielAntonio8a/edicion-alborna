#!/usr/bin/env python3
"""Propone cortes reversibles y, si hay Whisper local, marca palabras para revisión."""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

def capturar(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        raise ValueError(p.stderr[-1200:] or "No se pudo leer la grabación")
    return p

def medir(archivo):
    cmd = ["ffprobe", "-v", "error", "-show_entries",
           "format=duration:stream=codec_type,duration", "-of", "json", str(archivo)]
    meta = json.loads(capturar(cmd).stdout)
    video = next((s for s in meta["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError("Se necesita un video.")
    duracion = float(video.get("duration") or meta["format"]["duration"])
    sonido = any(s["codec_type"] == "audio" for s in meta["streams"])
    return duracion, sonido

def pausas(archivo, db, umbral, duracion):
    log = capturar(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(archivo),
                    "-vn", "-map", "0:a:0", "-af", f"silencedetect=noise={db}dB:d={umbral}",
                    "-f", "null", "-"]).stderr
    inicio = None
    lista = []
    for tipo, valor in re.findall(r"silence_(start|end):\s*([-+0-9.eE]+)", log):
        t = max(0.0, min(float(valor), duracion))
        if tipo == "start":
            inicio = t
        elif inicio is not None:
            if t - inicio > umbral:
                lista.append([inicio, t])
            inicio = None
    if inicio is not None and duracion - inicio > umbral:
        lista.append([inicio, duracion])
    return lista

def conservar(dic, duracion, margen):
    # Dejar aire antes y después de cada corte, sin introducir microtomas.
    cortes = []
    previo = 0.0
    for a, b in dic:
        if b-a <= 2*margen:
            continue
        fin = a+margen if a > 0.005 else 0.0
        if fin-previo >= 0.1:
            cortes.append((previo, fin))
        elif fin > previo + 0.005:
            continue
        previo = b-margen if b < duracion-0.005 else duracion
    if duracion-previo >= 0.1:
        cortes.append((previo, duracion))
    return cortes or [(0, duracion)]

def transcribir(archivo, modelo, destino):
    import whisper
    # Un .pt previamente descargado evita descargar modelos automáticamente.
    motor = whisper.load_model(str(modelo), device="cpu")
    datos = motor.transcribe(str(archivo), language="es", word_timestamps=True, fp16=False)
    palabras = [dict(inicio=round(float(p["start"]), 3), fin=round(float(p["end"]), 3),
                     palabra=p["word"].strip()) for s in datos["segments"] for p in s.get("words", [])]
    dudas = [p for p in palabras if re.fullmatch(r"e+h+|e+m+|m{2,}|este|pues|bueno",
             p["palabra"].strip("¿?,.!¡…").lower())]
    guardar(destino, {"texto":datos["text"], "palabras":palabras, "revisar_en_contexto":dudas})

def guardar(archivo, datos):
    with archivo.open("x", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
        f.write("\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("carpeta", type=Path, help="Carpeta nueva de trabajo")
    ap.add_argument("--db", type=float, default=-35)
    ap.add_argument("--umbral", type=float, default=0.25)
    ap.add_argument("--margen", type=float, default=0.08)
    ap.add_argument("--modelo", type=Path, help="Modelo .pt local oficial de openai-whisper")
    ap.add_argument("--revisar", action="store_true", help="Conservar la toma entera en el plan inicial")
    a = ap.parse_args()
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        ap.error("Se requieren ffmpeg y ffprobe en el PATH.")
    if not (-100 <= a.db < 0 and 0.05 <= a.umbral <= 60 and 0 <= a.margen < a.umbral/2):
        ap.error("Comprueba dB, umbral y margen. El margen debe ser menor que medio umbral.")
    archivo = a.video.resolve(strict=True)
    if a.modelo and (not a.modelo.is_file() or a.modelo.suffix != ".pt"):
        ap.error("Elige un modelo local .pt de origen confiable.")
    duracion, sonido = medir(archivo)
    lista = pausas(archivo, a.db, a.umbral, duracion) if sonido else []
    trozos = conservar(lista, duracion, a.margen)
    if a.revisar:
        trozos = [(0, duracion)]
    destino = a.carpeta
    destino.mkdir(parents=True, exist_ok=False)
    guardar(destino/"pausas.json", dict(duracion=duracion, audio=sonido, umbral=a.umbral,
            db=a.db, margen=a.margen, silencios=lista))
    guardar(destino/"plan.json", {"fps":30, "grafica_fps":15, "paleta":"tinta",
        "clips":[dict(archivo=str(archivo), entrada=round(x, 4), salida=round(y, 4),
                      zoom=1.0, ajuste="encajar") for x,y in trozos],
        "rotulos":[], "subtitulos":[], "sonidos":[]})
    print(f"{len(lista)} pausas. {len(trozos)} planos. Revisa {destino/'plan.json'} antes de montar.")
    if not sonido:
        print("Video sin pista de audio. Se conserva completo.")
    elif a.modelo:
        transcribir(archivo, a.modelo.resolve(), destino/"transcripcion.json")
        print("Revisa la transcripción y las posibles muletillas en contexto.")
    else:
        print("Sin transcripción. Usa --modelo con un .pt local para activar Whisper.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        raise SystemExit(f"Análisis incompleto. {exc}")
