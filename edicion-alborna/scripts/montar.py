#!/usr/bin/env python3
"""Render local de un plan JSON a MP4 vertical y SRT. No sobrescribe archivos."""
import argparse
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from analizar import medir

def numero(x, minimo, maximo, nombre):
    if isinstance(x,bool) or not isinstance(x,(float,int)) or not minimo <= x <= maximo:
        raise ValueError(f"{nombre} fuera de [{minimo}, {maximo}]")
    return x

def valor_tiempo(segundos):
    ms = round(segundos*1000)
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"

def fotograma(t,fps):
    return math.floor(t*fps+0.5)

def preparar(plan, base, tmp, w, incrustar):
    fps = plan.get("fps",30)
    gf = plan.get("grafica_fps",15 if fps==30 else 12)
    if fps not in (24,25,30,50,60) or gf not in (12,15):
        raise ValueError("Usa 24, 25, 30, 50 o 60 fps y gráficos de 12 o 15 fps.")
    h = w*16//9
    ins, filtros, fuentes, meta = [], [], {}, {}
    def local(x):
        p = (base/Path(x).expanduser()).resolve(strict=True)
        if not p.is_file():
            raise ValueError("Se requiere un archivo local.")
        return p
    def agregar(path):
        if path not in fuentes:
            fuentes[path]=len(fuentes)
            ins.extend(["-threads","2","-i",str(path)])
        return fuentes[path]
    for key in ("clips","rotulos","subtitulos","sonidos"):
        if not isinstance(plan.get(key,[]),list) or any(not isinstance(v,dict) for v in plan.get(key,[])):
            raise ValueError(f"{key} debe ser una lista de objetos.")
    clips=plan["clips"]
    if not clips:
        raise ValueError("Incluye una toma como mínimo.")
    partes=[]
    total=0
    for i,c in enumerate(clips):
        archivo=local(c["archivo"])
        if archivo not in meta:
            meta[archivo]=medir(archivo)
        largo, audio=meta[archivo]
        indice=agregar(archivo)
        a=numero(c["entrada"],0,largo,"entrada")
        b=numero(c["salida"],a,largo+.001,"salida")
        n=fotograma(b-a,fps)
        if n<1:
            raise ValueError(f"Toma {i+1} más corta que un fotograma.")
        total+=n
        dur=n/fps
        zoom=numero(c.get("zoom",1),1,1.5,"zoom")
        cx=numero(c.get("centro_x",.5),0,1,"centro_x")
        cy=numero(c.get("centro_y",.5),0,1,"centro_y")
        modo=c.get("ajuste","encajar")
        if modo=="llenar":
            encuadre=f"scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={w}:{h}:(iw-ow)*{cx}:(ih-oh)*{cy}"
        elif modo=="encajar":
            encuadre=f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x15151c"
        else:
            raise ValueError("ajuste debe ser llenar o encajar.")
        if zoom>1:
            encuadre+=f",scale={2*round(w*zoom/2)}:{2*round(h*zoom/2)},crop={w}:{h}:(iw-ow)*{cx}:(ih-oh)*{cy}"
        filtros.append(f"[{indice}:v:0]setpts=PTS-STARTPTS,trim=start={a}:end={b},setpts=PTS-STARTPTS,"
                       f"fps={fps},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},"
                       f"{encuadre},setsar=1,format=yuv420p,setpts=N/({fps}*TB)[v{i}]")
        if audio and not c.get("mudo",False):
            cadena=(f"[{indice}:a:0]asetpts=PTS-STARTPTS,atrim=start={a}:end={b},asetpts=PTS-STARTPTS,"
                    f"aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=duration={dur:.8f},"
                    f"afade=t=in:d=0.004,afade=t=out:st={max(0,dur-.004):.8f}:d=0.004")
        else:
            cadena=f"anullsrc=r=48000:cl=stereo,atrim=duration={dur:.8f},aformat=sample_fmts=fltp"
        filtros.append(f"{cadena}[a{i}]")
        partes.append(f"[v{i}][a{i}]")
    filtros.append("".join(partes)+f"concat=n={len(clips)}:v=1:a=1[base][voz]")
    duracion=total/fps
    def marca(t):
        return fotograma(numero(t,0,duracion+0.0001,"tiempo en montaje"),fps)
    cadena="base"
    srt=[]
    previo=0
    fuente=None
    capas=0
    for tipo in ("rotulos","subtitulos"):
        sub=tipo=="subtitulos"
        for e in plan.get(tipo,[]):
            ini,fin=marca(e["inicio"]),marca(e["fin"])
            if ini>=fin or fin>total:
                raise ValueError("Intervalo de gráfico o subtítulo inválido.")
            if sub:
                if ini<previo:
                    raise ValueError("Ordena los subtítulos sin solapamientos.")
                previo=fin
                txt=e["texto"].strip()
                if not txt or txt.count("\n")>1 or "\r" in txt:
                    raise ValueError("Revisa el texto de los subtítulos.")
                srt.append(f"{len(srt)+1}\n{valor_tiempo(ini/fps)} --> {valor_tiempo(fin/fps)}\n{txt}\n\n")
                if not incrustar:
                    continue
            if ("imagen" in e)==("texto" in e):
                raise ValueError("Cada gráfico necesita texto o imagen, solo uno.")
            from papel import crear,tipografia
            img=local(e["imagen"]) if "imagen" in e else None
            if not img and not fuente:
                fuente=tipografia(local(plan["fuente"]) if plan.get("fuente") else None)
            capa=crear(e,w,plan.get("paleta","tinta"),fuente,img,sub)
            x=numero(e.get("x",.47),0,1,"x")*w-capa.width/2
            y=numero(e.get("y",.735 if sub else .25),0,1,"y")*h-capa.height/2
            balanceo=not sub and e.get("balanceo",True)
            amp=max(1,round(w/270)) if balanceo else 0
            if x<amp or x+capa.width>w-amp or y<amp or y+capa.height>h-amp:
                raise ValueError(f"Capa {capas+1} fuera del encuadre. Ajusta x, y o el tamaño.")
            temporal=tmp/f"capa-{capas}.png"
            capa.save(temporal)
            k=agregar(temporal)
            # El plano real fluye a fps. Se escalona solamente el reloj del movimiento.
            reloj=f"floor(max(0,t-{ini}/{fps})*{gf}+0.00001)/{gf}"
            dx=f"{round(x)}+{amp}*sin(5*{reloj})"
            dy=f"{round(y)}+{amp}*cos(7*{reloj})"
            filtros.append(f"[{cadena}][{k}:v:0]overlay=x='{dx}':y='{dy}':eval=frame:eof_action=repeat:"
                           f"enable='gte(t,({ini}-0.25)/{fps})*lt(t,({fin}-0.25)/{fps})'[g{capas}]")
            cadena=f"g{capas}"
            capas+=1
    # Cuantizar el ataque al mismo cuadro que el gráfico y desplazar en muestras.
    audios=["[voz]"]
    if "narracion" in plan:
        loc=plan["narracion"]
        if not isinstance(loc,dict):
            raise ValueError("narracion debe ser un objeto.")
        k=agregar(local(loc["archivo"]))
        inicio=marca(loc.get("inicio",0))
        if inicio>=total:
            raise ValueError("Narración fuera de la pieza.")
        entrada=numero(loc.get("entrada",0),0,86400,"entrada de voz")
        db=numero(loc.get("ganancia_db",0),-80,6,"ganancia de voz")
        muestras=round(inicio*48000/fps)
        filtros.append(f"[{k}:a:0]asetpts=PTS-STARTPTS,atrim=start={entrada},asetpts=PTS-STARTPTS,"
                       f"aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,"
                       f"adelay={muestras}S:all=1[loc]")
        audios.append("[loc]")
    for j,s in enumerate(plan.get("sonidos",[])):
        k=agregar(local(s["archivo"]))
        inicio=marca(s["inicio"])
        if inicio>=total:
            raise ValueError("Sonido fuera de la pieza.")
        db=numero(s.get("ganancia_db",-18),-80,0,"ganancia_db")
        d=numero(s.get("duracion",duracion),.001,86400,"duracion")
        muestras=round(inicio*48000/fps)
        filtros.append(f"[{k}:a:0]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                       f"atrim=duration={d},volume={db}dB,adelay={muestras}S:all=1[s{j}]")
        audios.append(f"[s{j}]")
    filtros.append("".join(audios)+f"amix=inputs={len(audios)}:duration=first:normalize=0,"
                   "alimiter=limit=0.94:level=false:latency=true[audio]")
    filtros.append(f"[{cadena}]fps={fps},format=yuv420p[video]")
    grafo=tmp/"filtros.txt"
    grafo.write_text(";\n".join(filtros), encoding="utf-8")
    cmd=["ffmpeg","-hide_banner","-nostdin","-v","error","-n",*ins,"-filter_complex_threads","2",
         "-filter_complex_script",str(grafo),"-map","[video]","-map","[audio]","-map_metadata","-1",
         "-c:v","libx264","-threads","4","-crf","18","-preset","veryfast","-c:a","aac","-b:a","192k",
         "-t",f"{duracion:.8f}","-movflags","+faststart"]
    return cmd,"".join(srt),duracion

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan",type=Path)
    ap.add_argument("salida",type=Path)
    ap.add_argument("--previa",action="store_true",help="540 por 960 en vez de 1080 por 1920")
    ap.add_argument("--incrustar",action="store_true",help="Quemar también el SRT en la imagen")
    ap.add_argument("--validar",action="store_true",help="Revisar el plan y preparar capas sin codificar")
    a=ap.parse_args()
    if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):
        ap.error("Se requieren ffmpeg y ffprobe en el PATH.")
    salida=a.salida.absolute()
    archivo_srt=salida.with_suffix(".srt")
    if salida.suffix.lower()!=".mp4":
        ap.error("Usa salida .mp4.")
    if not a.validar and (salida.exists() or archivo_srt.exists()):
        ap.error("El destino MP4 o SRT ya existe. Usa un nombre nuevo.")
    data=json.loads(a.plan.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as d:
        cmd,srt,duracion=preparar(data,a.plan.resolve().parent,Path(d),540 if a.previa else 1080,a.incrustar)
        print(f"Plan de {len(data['clips'])} tomas, {duracion:.3f} segundos.")
        if a.validar:
            return
        salida.parent.mkdir(parents=True,exist_ok=True)
        temporal=Path(d)/"video.mp4"
        subprocess.run([*cmd,str(temporal)],check=True)
        real,sonido=medir(temporal)
        if abs(real-duracion)>0.08 or not sonido:
            raise ValueError(f"Verifica duración y audio. Resultado de {real} s.")
        with salida.open("xb") as f, temporal.open("rb") as fuente:
            shutil.copyfileobj(fuente,f)
        if srt:
            with archivo_srt.open("x",encoding="utf-8") as f:
                f.write(srt)
        print("Montaje generado en",salida)

if __name__=="__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, ImportError, TypeError) as exc:
        raise SystemExit(f"Revisa el plan y las dependencias. {exc}")
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"FFmpeg terminó con código {exc.returncode}. Revisa el diagnóstico anterior.")
