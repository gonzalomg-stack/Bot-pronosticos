"""Comprueba que modelo/datos.json y modelo/niveles.json son coherentes.

Uso: python3 modelo/validar.py   (sale con error si algo falla)
"""
import json, pathlib, sys, datetime

RAIZ = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((RAIZ / "modelo/datos.json").read_text(encoding="utf-8"))
N = json.loads((RAIZ / "modelo/niveles.json").read_text(encoding="utf-8"))
errores = []
datetime.date.fromisoformat(D["updated"])
for clave, L in D["leagues"].items():
    ids = [t[0] for t in L["teams"]]
    if len(set(ids)) != len(ids): errores.append(f"{clave}: equipos repetidos")
    for t in L["teams"]:
        if len(t) != 5 or not all(isinstance(x, int) and x >= 0 for x in t[2:]): errores.append(f"{clave}: fila mal formada {t}")
        if t[0] not in N.get(clave, {}): errores.append(f"{clave}: {t[0]} sin nivel en niveles.json")
    for k in ("goals", "corners", "yellows", "reds"):
        if k not in L: errores.append(f"{clave}: falta {k}")
    for f in L["fixtures"]:
        if len(f) != 6: errores.append(f"{clave}: partido mal formado {f}")
        elif f[1] not in ids or f[2] not in ids: errores.append(f"{clave}: partido con equipo desconocido {f}")
        else:
            try: datetime.datetime.strptime(f[0], "%Y-%m-%d %H:%M")
            except ValueError: errores.append(f"{clave}: fecha mal escrita {f[0]}")
            ref = f[3:6]
            if not (all(v is None for v in ref) or (all(isinstance(v, (int, float)) for v in ref) and 95 <= sum(ref) <= 105)):
                errores.append(f"{clave}: referencia 1X2 rara {f}")
    for i, s in L.get("stats", {}).items():
        if i not in ids: errores.append(f"{clave}: stats de equipo desconocido {i}")
        if len(s) != 4 or not isinstance(s[0], int) or s[0] <= 0: errores.append(f"{clave}: stats mal formadas {i} {s}")
for liga, equipos in D.get("players", {}).items():
    ids = {t[0] for t in D["leagues"].get(liga, {"teams": []})["teams"]}
    for eq, lista in equipos.items():
        if eq not in ids: errores.append(f"players {liga}: equipo desconocido {eq}")
        for j in lista:
            if len(j) != 6 or not isinstance(j[0], str) or not (0 < j[1] <= 1): errores.append(f"players {liga} {eq}: jugador mal formado {j}")
html = (RAIZ / "index.html").read_text(encoding="utf-8")
for marca in ("__DATA__", "__TIERS__", "__FECHA__"):
    if marca in html: errores.append(f"index.html todavía contiene {marca}: ejecuta modelo/construir.py")
if errores:
    print("\n".join(errores)); sys.exit(1)
print(f"Datos correctos: {sum(len(L['teams']) for L in D['leagues'].values())} equipos, {sum(len(L['fixtures']) for L in D['leagues'].values())} partidos, fecha {D['updated']}")
