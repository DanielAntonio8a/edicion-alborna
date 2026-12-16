"""Rótulos, subtítulos y contorno para recortes propios. Requiere Pillow 10+."""
import os
import random
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor

PALETAS = {
    "tinta": ("#192037", "#FFF4DA", "#FFBA35"),
    "mercado": ("#113D36", "#FFF4DB", "#A4EB94"),
    "noche": ("#201735", "#F9F0FF", "#C3A2FF"),
    "cancha": ("#122045", "#E3F1FC", "#69D7F8"),
    "casa": ("#481D25", "#FFF4DF", "#FF9F80"),
    "archivo": ("#242528", "#FFFAEB", "#DCCD99"),
}

def colores(valor):
    if isinstance(valor, str):
        if valor not in PALETAS:
            raise ValueError("Paleta desconocida. Usa " + ", ".join(PALETAS))
        return PALETAS[valor]
    if not isinstance(valor, list) or len(valor)!=3:
        raise ValueError("Una paleta personalizada requiere tres colores.")
    for color in valor:
        if not isinstance(color, str) or len(color)!=7 or not color.startswith("#"):
            raise ValueError("Usa colores #RRGGBB.")
        ImageColor.getrgb(color)
    return valor

def tipografia(ruta=None):
    if ruta:
        return str(Path(ruta).resolve(strict=True))
    opciones = [
        "~/Library/Fonts/Montserrat-Black.ttf", "~/Library/Fonts/Inter-ExtraBold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]
    for p in opciones:
        if Path(p).expanduser().is_file():
            return os.path.expanduser(p)
    if shutil.which("fc-match"):
        f = subprocess.check_output(["fc-match", "-f", "%{file}", "sans:bold"], text=True)
        if f:
            return f
    raise ValueError("Indica la ruta de una fuente TTF u OTF en 'fuente'.")

def recortar(im, escala, tinta, semilla):
    im = im.convert("RGBA")
    b = max(3, round(13*escala))
    margen = b*3
    w,h = im.width+2*margen, im.height+2*margen
    capa = Image.new("RGBA", (w,h))
    capa.alpha_composite(im,(margen,margen))
    alfa = capa.getchannel("A")
    # Un borde de papel claro y una sombra desplazada sin difuminado.
    borde = alfa.filter(ImageFilter.MaxFilter(2*b+1))
    pieza = Image.new("RGBA", (w,h), "#FFFCF4")
    pieza.putalpha(borde)
    pieza.alpha_composite(capa)
    salida = Image.new("RGBA", (w,h))
    sombra = Image.new("RGBA", (w,h), tinta)
    sombra.putalpha(borde)
    salida.alpha_composite(sombra,(b,b))
    salida.alpha_composite(pieza)
    return salida.rotate(random.Random(semilla).choice([-3,-2,2,3]),resample=Image.Resampling.BICUBIC,expand=True)

def tipografiar(texto, ancho, fuente, inicio, margen, relleno, tinta, simple):
    if not isinstance(texto, str) or not texto.strip() or len(texto)>140 or texto.count("\n")>1:
        raise ValueError("El texto debe tener una o dos líneas y hasta 140 caracteres.")
    test = ImageDraw.Draw(Image.new("L", (1,1)))
    for alto in range(inicio, max(10,round(ancho*0.034))-1,-1):
        tipo = ImageFont.truetype(fuente, alto)
        esp = max(2, alto//6)
        caja = test.multiline_textbbox((0,0),texto,font=tipo,spacing=esp,align="center")
        if caja[2]-caja[0]+margen*2<=ancho:
            break
    else:
        raise ValueError("Texto ilegible. Sepáralo en más rótulos o usa dos líneas.")
    w,h = caja[2]-caja[0]+2*margen,caja[3]-caja[1]+2*margen
    img = Image.new("RGBA",(w,h),relleno)
    d = ImageDraw.Draw(img)
    if not simple:
        rng = random.Random(texto)
        salto=max(6, round(ancho*.016))
        radio = max(1, salto//7)
        punto=Image.blend(Image.new("RGB",(1,1),relleno),Image.new("RGB",(1,1),tinta),.17).getpixel((0,0))
        for y in range(0,h,salto):
            for x in range((y//salto%2)*(salto//2),w,salto):
                d.ellipse((x-radio,y-radio,x+radio,y+radio),fill=punto)
        grano=Image.new("RGBA",(w,h))
        g=ImageDraw.Draw(grano)
        for _ in range(w*h//18):
            g.point((rng.randrange(w),rng.randrange(h)), fill=(9,7,4,rng.randint(5,28)))
        img.alpha_composite(grano)
        # Pequeñas irregularidades en los cuatro lados.
        for x in range(0,w,salto):
            for y,signo in ((0,1),(h-1,-1)):
                d.polygon([(x,y),(x+salto,y),(x+salto//2,y+signo*rng.randint(1,salto//3))],fill=(0,0,0,0))
        for y in range(0,h,salto):
            for x,signo in ((0,1),(w-1,-1)):
                d.polygon([(x,y),(x,y+salto),(x+signo*rng.randint(1,salto//3),y+salto//2)],fill=(0,0,0,0))
    d.multiline_text((margen-caja[0],margen-caja[1]),texto,font=tipo,fill=tinta,spacing=esp,align="center")
    return img

def crear(evento, ancho, paleta, fuente, imagen=None, subtitulo=False):
    k = ancho/1080
    tinta, papel, acento = colores(paleta)
    if imagen:
        with Image.open(imagen) as original:
            if original.format not in ("PNG","WEBP","JPEG") or getattr(original,"is_animated",False):
                raise ValueError("Se necesita una foto PNG, WebP o JPEG estática.")
            img = original.convert("RGBA")
        tam = float(evento.get("ancho",0.42))
        if not 0.1 <= tam <= 0.72:
            raise ValueError("El ancho de imagen va de 0.10 a 0.72.")
        img.thumbnail((round(ancho*tam),round(ancho*0.86)),Image.Resampling.LANCZOS)
        return recortar(img,k,tinta,"foto")
    texto = evento["texto"].strip()
    if subtitulo:
        return tipografiar(texto,round(ancho*.80),fuente,round(51*k),round(17*k),
                            (15,15,20,225),"white",True)
    img = tipografiar(texto.upper(),round(ancho*.72),fuente,round(102*k),round(31*k),
                     papel if evento.get("papel") else acento,tinta,False)
    return recortar(img,k,tinta,texto)
