"""Convierte las listas de playerstats.football en datos por jugador.

Uso: python3 modelo/jugadores.py
Lee modelo/jugadores/<liga>.txt (secciones ## sot, ## fc, ## fd, ## yc con
líneas "jugador|equipo|minutos|total": tiros a puerta, faltas cometidas,
faltas recibidas y amarillas; los 50 primeros de cada lista) y escribe
"players" en modelo/datos.json:
  players[liga][id_equipo] = [[nombre, cuota_minutos, sot90, fc90, fd90, yc90], ...]
cuota_minutos = parte de los minutos del equipo que juega (0-1); las tasas son
por 90 minutos (suavizadas hacia la mediana de su lista con 270 minutos de peso)
o null si el jugador no aparece en esa lista.
"""
import json, math, pathlib, unicodedata, sys

RAIZ = pathlib.Path(__file__).resolve().parent
EQUIPOS = {
 "laliga": {"Real Madrid":"RMA","FC Barcelona":"BAR","Osasuna":"OSA","Real Betis":"BET","Racing Santander":"RAC","Rayo Vallecano":"RVC","Villarreal":"VIL","Levante":"LEV","Deportivo Alavés":"ALA","Elche":"ELC","Deportivo La Coruña":"DEP","Atlético de Madrid":"ATM","Real Sociedad":"RSO","Espanyol":"ESP","Málaga":"MCF","Celta de Vigo":"RCC","Getafe":"GET","Athletic Club":"ATH","Valencia":"VCF","Sevilla":"SEV"},
 "premier": {"Manchester City":"MCI","AFC Bournemouth":"BOU","Leeds United":"LEE","Everton":"EVE","Manchester United":"MUN","Newcastle United":"NEW","Liverpool":"LFC","Chelsea":"CFC","Ipswich Town":"IPS","Aston Villa":"AVL","Brighton & Hove Albion":"BRI","Fulham":"FUL","Coventry City":"COV","Arsenal":"ARS","Brentford":"BRE","Hull City":"HUL","Nottingham Forest":"NFO","Crystal Palace":"CRY","Tottenham Hotspur":"TOT","Sunderland":"SUN"},
 "seriea": {"Como":"COM","Venezia":"VEN","Inter":"INT","Roma":"ROM","AC Milan":"ACM","Frosinone":"FRO","Parma":"PAR","Atalanta":"ATA","Fiorentina":"FIO","Bologna":"BFC","Sassuolo":"SAS","Lazio":"LAZ","Udinese":"UDI","Monza":"MON","Juventus":"JUV","Napoli":"NAP","Torino":"TOR","Lecce":"LEC","Cagliari":"CAG","Genoa":"GEN"},
 "bundesliga": {"Werder Bremen":"SVW","Bayer 04 Leverkusen":"LEV","Bayern München":"BMU","FC Bayern München":"BMU","SC Freiburg":"SCF","FC Augsburg":"FCA","FSV Mainz 05":"M05","VfB Stuttgart":"VFB","Borussia Dortmund":"BVB","RB Leipzig":"RBL","Eintracht Frankfurt":"SGE","FC Köln":"KOE","Elversberg":"SVE","TSG Hoffenheim":"TSG","Schalke 04":"SCH","Hamburger SV":"HSV","Paderborn":"PAD","Borussia Mönchengladbach":"BMG","FC Union Berlin":"UNI"},
 "ligue1": {"Paris":"PAR","Paris FC":"PAR","Rennes":"REN","Olympique Marseille":"OLM","Nice":"NIC","Lens":"RCL","PSG":"PSG","Paris Saint Germain":"PSG","Paris Saint-Germain":"PSG","Le Havre":"HAC","Brest":"STB","Le Mans":"MAN","Toulouse":"TFC","Strasbourg":"RCS","Auxerre":"AUX","Olympique Lyonnais":"OL","LOSC Lille":"LIL","Lille":"LIL","Troyes":"EST","Monaco":"ASM","Lorient":"FCL","Angers SCO":"ANG"},
}
CLAVES = ["sot", "fc", "fd", "yc"]
norm = lambda s: unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower().replace("'", "").replace("’", "")


def leer(liga):
    f = RAIZ / "jugadores" / f"{liga}.txt"
    if not f.exists(): return None
    sec, out = None, {k: [] for k in CLAVES}
    for linea in f.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea.startswith("## "): sec = linea[3:].strip(); continue
        if not linea or sec not in out: continue
        p = [x.strip() for x in linea.split("|")]
        if len(p) != 4: continue
        try: out[sec].append((p[0], p[1], int(p[2].replace(".", "").replace(",", "")), int(p[3])))
        except ValueError: continue
    return out


def main():
    ruta = RAIZ / "datos.json"; D = json.loads(ruta.read_text(encoding="utf-8"))
    jugadores, avisos = {}, []
    for liga, mapa in EQUIPOS.items():
        listas = leer(liga)
        if not listas: avisos.append(f"{liga}: sin archivo"); continue
        ids = {t[0] for t in D["leagues"][liga]["teams"]}
        reg = {}
        for k in CLAVES:
            filas = listas[k]
            if not filas: avisos.append(f"{liga}: lista {k} vacía"); continue
            pj = max(1, math.ceil(max(f[2] for f in filas) / 90))  # jornadas de la foto de esa lista
            tasas = sorted(f[3] / f[2] * 90 for f in filas if f[2] >= 90)
            r0 = tasas[len(tasas) // 2]  # mediana de la lista: se suaviza hacia ella con 270 minutos de peso
            for nombre, equipo, minutos, total in filas:
                eq = mapa.get(equipo)
                if not eq or eq not in ids: avisos.append(f"{liga}: equipo desconocido '{equipo}'"); continue
                if minutos < 90: continue
                r = reg.setdefault((norm(nombre), eq), {"n": nombre, "eq": eq, "cuota": 0})
                r[k] = round((total + 270 * r0 / 90) / (minutos + 270) * 90, 2)
                r["cuota"] = max(r["cuota"], min(1.0, minutos / (pj * 90)))
        por_eq = {}
        for r in reg.values():
            por_eq.setdefault(r["eq"], []).append([r["n"], round(max(0.2, r["cuota"]), 2)] + [r.get(k) for k in CLAVES])
        for eq in por_eq: por_eq[eq].sort(key=lambda x: -((x[2] or 0) * x[1]))
        jugadores[liga] = por_eq
    D["players"] = jugadores
    ruta.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(v) for L in jugadores.values() for v in L.values())
    print(f"{n} jugadores en {sum(len(L) for L in jugadores.values())} equipos")
    for a in sorted(set(avisos)): print("Aviso:", a)


if __name__ == "__main__":
    main()
