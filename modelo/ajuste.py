"""Ajusta los parámetros del modelo contra probabilidades de referencia.

Uso: python3 modelo/ajuste.py
Necesita numpy y scipy. Lee datos.json (clasificaciones y próxima jornada
con probabilidades de referencia) y niveles.json (nivel de plantilla 1-5).
"""
import json, math, pathlib
from scipy.optimize import minimize

AQUI = pathlib.Path(__file__).parent
D = json.loads((AQUI / "datos.json").read_text(encoding="utf-8"))
NIV = json.loads((AQUI / "niveles.json").read_text(encoding="utf-8"))


def pois(l, k):
    return math.exp(-l) * l**k / math.factorial(k)


def probs_1x2(lh, la, rho, n=11):
    ph = pd = pa = 0.0
    for i in range(n):
        for j in range(n):
            p = pois(lh, i) * pois(la, j)
            if i == 0 and j == 0: p *= 1 - lh * la * rho
            elif i == 0 and j == 1: p *= 1 + lh * rho
            elif i == 1 and j == 0: p *= 1 + la * rho
            elif i == 1 and j == 1: p *= 1 - rho
            if i > j: ph += p
            elif i == j: pd += p
            else: pa += p
    s = ph + pd + pa
    return ph / s, pd / s, pa / s


def modelo(a, k, b, H, rho):
    out = []
    for clave, lg in D["leagues"].items():
        if clave == "champions": continue
        T = {t[0]: t for t in lg["teams"]}
        ppg = [(3 * t[2] + t[3]) / sum(t[2:5]) for t in lg["teams"]]
        m = sum(ppg) / len(ppg)
        nm = sum(NIV[clave].values()) / len(NIV[clave])

        def fuerza(i):
            t = T[i]; pj = sum(t[2:5]); pts = 3 * t[2] + t[3]
            return a * (pts - m * pj) / (pj + k) + b * (NIV[clave][i] - nm)

        g = lg["goals"]
        for f in lg["fixtures"]:
            x = math.asinh((fuerza(f[1]) - fuerza(f[2]) + H) / (2 * g))
            out.append((probs_1x2(g * math.exp(x), g * math.exp(-x), rho), [v / 100 for v in f[3:6]], f[1], f[2]))
    return out


def perdida(q, k=6):
    a, b, H, rho = q
    if abs(rho) > 0.3: return 1e9
    return -sum(sum(r * math.log(max(m, 1e-9)) for m, r in zip(mp, ref)) for mp, ref, _, _ in modelo(a, k, b, H, rho))


if __name__ == "__main__":
    r = minimize(perdida, [1.2, 0.3, 0.3, -0.05], method="Nelder-Mead")
    a, b, H, rho = r.x
    print(f"a={a:.3f} k=6 b={b:.3f} H={H:.3f} rho={rho:.3f}")
    filas = modelo(a, 6, b, H, rho)
    err = [abs(mp[i] - ref[i]) * 100 for mp, ref, _, _ in filas for i in range(3)]
    print(f"{len(filas)} partidos, error medio {sum(err)/len(err):.1f} puntos")


def champions(b, c, H, a=0.658, k=6, rho=-0.027):
    """Champions: puntos en la fase de liga + nivel + forma en la liga doméstica."""
    dom = {}
    for clave, lg in D["leagues"].items():
        if clave == "champions": continue
        ppg = [(3 * t[2] + t[3]) / sum(t[2:5]) for t in lg["teams"]]; m = sum(ppg) / len(ppg)
        for t in lg["teams"]:
            dom[t[0]] = a * ((3 * t[2] + t[3]) - m * sum(t[2:5])) / (sum(t[2:5]) + k)
    U = D["leagues"]["champions"]; T = {t[0]: t for t in U["teams"]}
    ppg = [(3 * t[2] + t[3]) / sum(t[2:5]) for t in U["teams"]]; m = sum(ppg) / len(ppg)
    nm = sum(NIV["champions"].values()) / len(NIV["champions"])
    def fuerza(i):
        t = T[i]
        return a * ((3 * t[2] + t[3]) - m * sum(t[2:5])) / (sum(t[2:5]) + k) + b * (NIV["champions"][i] - nm) + c * dom.get(i, 0)
    out = []
    for f in U["fixtures"]:
        x = math.asinh((fuerza(f[1]) - fuerza(f[2]) + H) / (2 * U["goals"]))
        out.append((probs_1x2(U["goals"] * math.exp(x), U["goals"] * math.exp(-x), rho), [v / 100 for v in f[3:6]], f[1], f[2]))
    return out


if __name__ == "__main__":
    pu = lambda q: -sum(sum(r * math.log(max(m, 1e-9)) for m, r in zip(mp, ref)) for mp, ref, _, _ in champions(*q))
    r = minimize(pu, [0.3, 0.5, 0.27], method="Nelder-Mead")
    b, c, H = r.x
    filas = champions(b, c, H)
    err = [abs(mp[i] - ref[i]) * 100 for mp, ref, _, _ in filas for i in range(3)]
    print(f"Champions: b={b:.3f} c={c:.3f} H={H:.3f} · {len(filas)} partidos, error medio {sum(err)/len(err):.1f} puntos")
