"""Construye el instalador desde la versión de trabajo y comprueba ambas descargas."""
import argparse
import ast
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "edicion-alborna"
SOURCES = ["SKILL.md"] + [
    path.relative_to(ROOT).as_posix()
    for folder in ("assets", "references", "scripts")
    for path in sorted((ROOT / folder).rglob("*"))
    if path.is_file() and path.suffix in (".py", ".json", ".md")
]

def check(value, message):
    if not value:
        raise ValueError(message)

def verify(data, folder):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        check(archive.testzip() is None, "Archivo corrupto")
        names = [i.filename for i in archive.infolist() if not i.is_dir()]
        expected = {folder + "/" + name for name in SOURCES}
        check(len(names) == len(set(names)) and set(names) == expected,
              f"Contenido incorrecto o duplicado. Diferencias: {set(names) ^ expected}")
        check(sum(PurePosixPath(n).name == "SKILL.md" for n in names)==1,
              "Debe haber exactamente un SKILL.md")
        for entry in names:
            content = archive.read(entry)
            path = PurePosixPath(entry)
            check(".." not in path.parts and not path.is_absolute(), entry)
            check(not zipfile.is_zipfile(io.BytesIO(content)), "ZIP anidado en "+entry)
            check(content == (ROOT / path.relative_to(folder)).read_bytes(), "Archivo distinto "+entry)
            text = content.decode("utf-8")
            if path.suffix == ".py":
                ast.parse(text)
            if path.suffix == ".json":
                json.loads(text)
            if path.suffix == ".md":
                for href in re.findall(r"\]\(([^)]+)\)", text):
                    if not href.startswith(("https://","http://","#")):
                        check(str(path.parent / href) in expected,"Enlace ausente "+href)
        skill = archive.read(folder+"/SKILL.md").decode("utf-8")
        front = re.match(r'^---\nname: ([a-z0-9-]+)\ndescription: "([^"\n]+)"\n---\n',skill)
        check(front and front[1]==NAME and len(front[2])<=200,"Revisar nombre y descripción")
        print(f"{folder} · {len(names)} archivos · 1 SKILL.md · 0 archivos comprimidos internos · descripción de {len(front[2])} caracteres")

def build():
    data = io.BytesIO()
    with zipfile.ZipFile(data,"w") as z:
        for rel in SOURCES:
            path=ROOT/rel
            check(not path.is_symlink(), "Enlace simbólico inesperado")
            info=zipfile.ZipInfo(NAME+"/"+rel,(2026,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,path.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return data.getvalue()

if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--generar",action="store_true",help="Regenerar los dos instaladores desde las fuentes locales")
    ap.add_argument("--arbol",default="HEAD",help="Referencia o árbol Git que se quiere comprobar")
    ap.add_argument("--descarga",type=Path,help="Verificar también una descarga de la rama main")
    args=ap.parse_args()
    if args.generar:
        package=build()
        verify(package,NAME)
        for ext in ("zip","skill"):
            (ROOT / (NAME+"."+ext)).write_bytes(package)
    for ext in ("zip","skill"):
        verify((ROOT/(NAME+"."+ext)).read_bytes(),NAME)
    prefix=NAME+"-main"
    snapshot=subprocess.check_output(["git","archive","--format=zip","--prefix="+prefix+"/",args.arbol],cwd=ROOT)
    verify(snapshot,prefix)
    if args.descarga:
        verify(args.descarga.read_bytes(),prefix)
