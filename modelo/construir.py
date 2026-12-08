"""Genera index.html a partir de plantilla.html y los datos.

Uso: python3 modelo/construir.py
Lee modelo/datos.json (clasificaciones, jornada, medias y datos por equipo)
y modelo/niveles.json (nivel de plantilla 1-5) y escribe index.html.
"""
import json, pathlib, datetime

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def main():
    datos = json.loads((RAIZ / "modelo/datos.json").read_text(encoding="utf-8"))
    niveles = json.loads((RAIZ / "modelo/niveles.json").read_text(encoding="utf-8"))
    f = datetime.date.fromisoformat(datos["updated"])
    corta = f"{f.day} {MESES[f.month - 1][:3]} {f.year}"
    larga = f"{f.day} de {MESES[f.month - 1]} de {f.year}"
    js_datos = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    js_niveles = json.dumps(niveles, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (RAIZ / "plantilla.html").read_text(encoding="utf-8")
    for clave, valor in [("__DATA__", js_datos), ("__TIERS__", js_niveles), ("__FECHA_LARGA__", larga), ("__FECHA__", corta)]:
        assert clave in html, f"Falta {clave} en plantilla.html"
        html = html.replace(clave, valor)
    (RAIZ / "index.html").write_text(html, encoding="utf-8")
    print(f"index.html generado con datos al {larga}")


if __name__ == "__main__":
    main()
