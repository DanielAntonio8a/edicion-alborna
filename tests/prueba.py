"""Prueba local sin red, videos privados ni modelos. Ejecutar desde la raíz del repo."""
import array
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "edicion-alborna"
PY = [sys.executable,"-B"]
M = PY+[str(ROOT/"scripts/montar.py")]
A = PY+[str(ROOT/"scripts/analizar.py")]

def run(cmd, error=False):
    p=subprocess.run(cmd,capture_output=True,cwd=base)
    if (p.returncode!=0)!=error:
        raise RuntimeError(p.stderr.decode(errors="replace")[-2000:] or "Estado de ejecución inesperado")
    return p.stdout

def video(path, fuente, audio=None):
    cmd=["ffmpeg","-v","error","-f","lavfi","-i",fuente]
    if audio:
        cmd+=["-f","lavfi","-i",audio,"-c:a","aac"]
    run(cmd+["-c:v","libx264","-pix_fmt","yuv420p",path])

def leer(path):
    return json.loads((base/path).read_text(encoding="utf-8"))

def salvar(datos):
    (base/"plan.json").write_text(json.dumps(datos),encoding="utf-8")

def mostrar(path):
    return json.loads(run(["ffprobe","-v","error","-show_streams","-of","json",path]))["streams"]

with tempfile.TemporaryDirectory() as d:
    base=Path(d)
    video("telefono.mp4","testsrc2=s=180x320:r=30:d=5",
          "sine=frequency=300:duration=5:sample_rate=48000,volume=enable='between(t,1,1.8)':volume=0")
    video("receta.mp4","color=c=0x175147:s=320x180:r=24:d=3")
    run(["ffmpeg","-v","error","-f","lavfi","-i","sine=frequency=1100:duration=0.22:sample_rate=48000","papel.wav"])
    run(A+["telefono.mp4","analisis"])
    assert len(leer("analisis/pausas.json")["silencios"])==1
    assert len(leer("analisis/plan.json")["clips"])==2
    run(A+["telefono.mp4","revision","--revisar"])
    assert len(leer("revision/plan.json")["clips"])==1
    run(A+["receta.mp4","mudo"])
    assert not leer("mudo/pausas.json")["audio"]
    plan=leer(ROOT/"assets/plan.ejemplo.json")
    salvar(plan)
    prev=M+["plan.json","prueba.mp4","--previa","--incrustar"]
    run(prev+["--validar"])
    assert not (base/"prueba.mp4").exists()
    run(prev)
    v,a=mostrar("prueba.mp4")
    assert (v["width"],v["height"],v["codec_name"],a["codec_name"])==(540,960,"h264","aac")
    assert int(v["nb_frames"])==195 and abs(float(a["duration"])-6.5)<.04
    assert "¿Otra vez" in (base/"prueba.srt").read_text(encoding="utf-8")
    raw=run(["ffmpeg","-v","error","-i","prueba.mp4","-map","0:a","-ac","1","-ar","48000","-f","s16le","-"])
    snd=array.array("h",raw)
    inicio=next(i for i in range(4*48000,len(snd)) if abs(snd[i])>170)
    assert abs(inicio/48000-4.2)<1/30
    run(prev,error=True)
    plan["subtitulos"][1]["inicio"]=1.0
    salvar(plan)
    run(prev+["--validar"],error=True)
    plan["subtitulos"][1]["inicio"]=2.0
    plan.update(fps=24,grafica_fps=12,narracion={"archivo":"telefono.mp4","inicio":1.3,"entrada":0.2})
    for c in plan["clips"]:
        c["mudo"]=True
    salvar(plan)
    run(M+["plan.json","otra.mp4","--previa"])
    v,a=mostrar("otra.mp4")
    assert int(v["nb_frames"])==156 and abs(float(a["duration"])-6.5)<.05
    print("Correcto. Pausas, toma muda, dos cadencias, rótulos, subtítulos, mezcla, sincronía y protección de la salida.")
