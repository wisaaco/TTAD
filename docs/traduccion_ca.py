"""Mantiene la versión en catalán de los notebooks (notebooks_ca/).

El código y las salidas vienen siempre del notebook en español. Solo se traducen
las celdas markdown y los comentarios del código. Cada celda traducida guarda en
sus metadatos un hash de la celda original, para detectar cambios posteriores.

    python docs/traduccion_ca.py extract NB [--all]   # celdas pendientes de traducir
    python docs/traduccion_ca.py apply NB FICHERO     # genera el notebook en catalán
    python docs/traduccion_ca.py sync                 # copia data/ e images/
    python docs/traduccion_ca.py check                # comprueba que todo está al día

NB es la ruta relativa a notebooks/, p. ej. 01_Python/01_BasicConcepts.ipynb.

Formato de `extract` y de `apply`: cada celda empieza con una línea `%%%% m N`
(markdown, seguida del texto completo) o `%%%% c N` (código, seguida de sus
comentarios, uno por línea y en el mismo orden).
"""
import copy
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tokenize
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ES = RAIZ / "notebooks"
CA = RAIZ / "notebooks_ca"
CLAVE = "ttad_es"
BLOB_ES = "blob/main/notebooks/"
BLOB_CA = "blob/main/notebooks_ca/"


def leer(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def fuente(celda):
    return "".join(celda["source"])


def resumen(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]


def notebooks():
    return sorted(
        p.relative_to(ES).as_posix()
        for p in ES.rglob("*.ipynb")
        if not any(parte.startswith(".") for parte in p.relative_to(ES).parts)
    )


def comentarios(codigo):
    """Posiciones (línea, columna) de los comentarios de una celda de código."""
    lineas = codigo.split("\n")
    # Las líneas mágicas (%, !) no son Python: se neutralizan sin mover posiciones.
    limpio = "\n".join(
        re.sub(r"\S.*", "pass", l) if re.match(r"\s*[%!]", l) else l for l in lineas
    )
    try:
        if codigo.lstrip().startswith("%%"):
            raise SyntaxError
        return [
            t.start
            for t in tokenize.generate_tokens(io.StringIO(limpio).readline)
            if t.type == tokenize.COMMENT
        ]
    except (tokenize.TokenError, SyntaxError):
        return [
            (i, len(l) - len(l.lstrip()))
            for i, l in enumerate(lineas, 1)
            if l.lstrip().startswith("#")
        ]


def textos_comentarios(codigo):
    lineas = codigo.split("\n")
    return [lineas[f - 1][c:] for f, c in comentarios(codigo)]


def poner_comentarios(codigo, nuevos):
    lineas = codigo.split("\n")
    for (f, c), nuevo in zip(comentarios(codigo), nuevos, strict=True):
        lineas[f - 1] = lineas[f - 1][:c] + nuevo
    return "\n".join(lineas)


def sin_comentarios(codigo):
    return poner_comentarios(codigo, ["#"] * len(comentarios(codigo)))


def traducibles(nb):
    for i, celda in enumerate(nb["cells"]):
        texto = fuente(celda)
        if celda["cell_type"] == "markdown" and texto.strip():
            yield i, "m", texto
        elif celda["cell_type"] == "code" and comentarios(texto):
            yield i, "c", "\n".join(textos_comentarios(texto))


def ya_traducidas(rel):
    """hash del original -> fuente traducida, según el notebook en catalán actual."""
    ruta = CA / rel
    if not ruta.exists():
        return {}
    return {
        c["metadata"][CLAVE]: fuente(c)
        for c in leer(ruta)["cells"]
        if CLAVE in c["metadata"]
    }


def extract(rel, todo=False):
    nb = leer(ES / rel)
    hechas = {} if todo else ya_traducidas(rel)
    for i, tipo, texto in traducibles(nb):
        if resumen(fuente(nb["cells"][i])) not in hechas:
            print(f"%%%% {tipo} {i}\n{texto}")


def apply(rel, fichero):
    partes = re.split(r"^%%%% ([mc]) (\d+)\n", Path(fichero).read_text(encoding="utf-8"), flags=re.M)
    nuevas = {
        (partes[k], int(partes[k + 1])): partes[k + 2].rstrip("\n")
        for k in range(1, len(partes), 3)
    }
    nb = leer(ES / rel)
    hechas = ya_traducidas(rel)
    salida = copy.deepcopy(nb)
    errores = []
    for i, tipo, _ in traducibles(nb):
        original = fuente(nb["cells"][i])
        clave = resumen(original)
        if (tipo, i) in nuevas:
            texto = nuevas.pop((tipo, i))
            if tipo == "c":
                esperados = len(comentarios(original))
                lineas = texto.split("\n")
                if len(lineas) != esperados or not all(l.startswith("#") for l in lineas):
                    errores.append(f"celda {i}: se esperaban {esperados} comentarios, hay {len(lineas)}")
                    continue
                texto = poner_comentarios(original, lineas)
            texto = texto.replace(BLOB_ES, BLOB_CA)
        elif clave in hechas:
            texto = hechas[clave]
        else:
            errores.append(f"celda {i} ({tipo}): sin traducción")
            continue
        celda = salida["cells"][i]
        celda["source"] = texto.splitlines(keepends=True)
        celda["metadata"][CLAVE] = clave
    errores += [f"celda {i} ({t}): no existe en el original" for t, i in nuevas]
    if errores:
        sys.exit(f"{rel}:\n  " + "\n  ".join(errores))
    ruta = CA / rel
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(salida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("OK", rel)


def recursos():
    """Ficheros no ignorados por git de notebooks/, sin notebooks ni configuración."""
    lista = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "notebooks"],
        cwd=RAIZ, capture_output=True, text=True, check=True,
    ).stdout.split("\0")
    for nombre in filter(None, lista):
        ruta = RAIZ / nombre
        if ruta.is_file() and ruta.suffix != ".ipynb" and ruta.name not in ("pyproject.toml", ".DS_Store"):
            yield ruta.relative_to(ES)


def sync():
    for rel in recursos():
        (CA / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ES / rel, CA / rel)
    print("OK")


def check():
    problemas = []
    for rel in notebooks():
        if not (CA / rel).exists():
            problemas.append(f"{rel}: falta")
            continue
        es, ca = leer(ES / rel)["cells"], leer(CA / rel)["cells"]
        if len(es) != len(ca):
            problemas.append(f"{rel}: distinto número de celdas")
            continue
        for i, (a, b) in enumerate(zip(es, ca)):
            ta, tb = fuente(a), fuente(b)
            marca = b["metadata"].get(CLAVE)
            if marca and marca != resumen(ta):
                problemas.append(f"{rel}: celda {i} desactualizada")
            elif a["cell_type"] != b["cell_type"]:
                problemas.append(f"{rel}: celda {i} de otro tipo")
            elif a["cell_type"] == "code" and sin_comentarios(ta) != sin_comentarios(tb):
                problemas.append(f"{rel}: celda {i} con código distinto")
            elif a.get("outputs") != b.get("outputs"):
                problemas.append(f"{rel}: celda {i} con salidas distintas")
            elif not marca and ta != tb:
                problemas.append(f"{rel}: celda {i} sin traducir")
    sobran = {p.relative_to(CA).as_posix() for p in CA.rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts}
    problemas += [f"{rel}: sobra" for rel in sorted(sobran - set(notebooks()))]
    for rel in recursos():
        if not (CA / rel).exists() or (CA / rel).read_bytes() != (ES / rel).read_bytes():
            problemas.append(f"{rel}: recurso sin sincronizar")
    print("\n".join(problemas) or "Todo al día")
    return bool(problemas)


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["extract", rel]:
            extract(rel)
        case ["extract", rel, "--all"]:
            extract(rel, todo=True)
        case ["apply", rel, fichero]:
            apply(rel, fichero)
        case ["sync"]:
            sync()
        case ["check"]:
            sys.exit(check())
        case _:
            sys.exit(__doc__)
