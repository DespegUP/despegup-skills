#!/usr/bin/env python3
"""Comprueba una tanda de reels: python3 comprobar_tanda.py tanda.json [--usadas PALABRA1,PALABRA2] [--ritmo 4.4]
Errores = hay que arreglarlo. Avisos = decide tú. Solo biblioteca estándar."""
import argparse, json, re, sys

FUNCIONES = {"alcance", "guardados", "vinculo", "conversacion", "registro"}
# estructura: ({bloque: None | (mín, máx) si es lista}, opcionales, (seg. mín, seg. máx))
E = {
    "hablado": (dict(gancho=None, apertura=None, pendiente=None, desarrollo=None, cierre=None, matiz=None, cta=None), {"apertura", "pendiente", "matiz"}, (20, 50)),
    "casillas": (dict(gancho=None, apertura=None, casillas=(4, 4), cierre=None, cta=None), set(), (30, 65)),
    "senales": (dict(gancho=None, apertura=None, senales=(3, 3), giro=None, cierre=None, cta=None), set(), (20, 55)),
    "anafora": (dict(gancho=None, vueltas=(3, 8), giro=None, cierre=None, cta=None), set(), (15, 45)),
    "paradoja": (dict(gancho=None, apertura=None, giro=None, desarrollo=None, cierre=None, cta=None), set(), (30, 60)),
    "imperativo": (dict(gancho=None, apertura=None, lista=(3, 3), espejo=None, cierre=None, cta=None), set(), (30, 60)),
    "rafaga": (dict(gancho=None, bloques=(3, 3), giro=None, cierre=None, cta=None), set(), (25, 55)),
    "microaccion": (dict(gancho=None, apertura=None, giro=None, desarrollo=None, cierre=None, cta=None), set(), (20, 50)),
    "definicion": (dict(gancho=None, lista=(3, 8), cierre=None, cta=None), set(), (12, 35)),
    "visual": (dict(gancho=None, giro=None, cta=None), {"cta"}, (0, 15)),
}
SIN_RETENCION = {"anafora", "definicion", "visual"}
RETENCION = ("prueba", "bucle1", "bucle2")
ARRANQUE = re.compile(r"^[¡\"«“]*(hola|buenas|hoy (os|te|vengo|vamos)|en este (v[ií]deo|reel)|bueno|os traigo|te voy a contar)\b", re.I)
RELLENO = re.compile(r"y eso lo cambia todo|la clave está en|en definitiva|sin más dilación|un antes y un después|imagina que por un momento", re.I)
n_pal = lambda t: len(re.findall(r"\w+", t))
norm = lambda t: re.sub(r"\W+", " ", t.lower()).strip()


def comprobar(d, usadas, ritmo):
    err, av, filas = [], [], []
    angulos, palabras, previo = {}, {u.lower(): "otro reel" for u in usadas}, None
    estr_previa, usos = None, {}
    for i, r in enumerate(d["reels"], 1):
        c = r.get("codigo") or f"reel {i}"
        b = r.get("bloques", {})
        e = r.get("estructura")
        if e not in E:
            err.append(f"{c}: estructura «{e}»; vale {', '.join(E)}"); continue
        esquema, opcionales, (smin, smax) = E[e]
        partes = []
        for k, rango in esquema.items():
            v = b.get(k)
            if not v:
                if k not in opcionales and not (k == "cta" and r.get("funcion") == "vinculo"):
                    err.append(f"{c}: falta el bloque {k} ({e})")
                continue
            if rango:
                if not isinstance(v, list) or not rango[0] <= len(v) <= rango[1]:
                    err.append(f"{c}: {k} lleva {rango[0] if rango[0] == rango[1] else f'de {rango[0]} a {rango[1]}'} elementos")
                partes += v if isinstance(v, list) else [v]
            else:
                partes.append(v)
        for k in set(b) - set(esquema):
            err.append(f"{c}: el bloque {k} no es de la estructura {e}")
        if e == "casillas":
            for q in b.get("casillas") or []:
                if "?" not in q:
                    err.append(f"{c}: cada casilla lleva su pregunta («{q[:40]}»)")
        if e == "definicion" and r.get("palabra"):
            err.append(f"{c}: definición cierra con seguir la cuenta, sin palabra clave")
        ret = r.get("retencion")
        if ret:
            if e in SIN_RETENCION:
                err.append(f"{c}: {e} no lleva esqueleto de retención")
            for k in RETENCION:
                if not ret.get(k):
                    err.append(f"{c}: al esqueleto de retención le falta {k}")
            partes += [ret[k] for k in RETENCION if ret.get(k)]
            smin, smax = 45, 90
        if e == estr_previa:
            err.append(f"{c}: misma estructura que el reel anterior ({e})")
        estr_previa = e
        usos[e] = usos.get(e, 0) + 1
        if r.get("funcion") not in FUNCIONES:
            err.append(f"{c}: función «{r.get('funcion')}»; vale {', '.join(sorted(FUNCIONES))}")
        for k in ("formato", "persona", "pantalla", "texto"):
            if not r.get(k):
                err.append(f"{c}: falta {k}")
        a = str(r.get("angulo", "")).zfill(2)
        if a in angulos:
            err.append(f"{c}: repite el ángulo {a} de {angulos[a]}")
        angulos.setdefault(a, c)
        if previo and r.get("formato") == previo:
            av.append(f"{c}: mismo formato que el anterior ({previo})")
        previo = r.get("formato")
        g = b.get("gancho", "")
        if n_pal(g) > 17:
            av.append(f"{c}: gancho de {n_pal(g)} palabras ({n_pal(g)/ritmo:.0f} s); mejor 17 o menos")
        if ARRANQUE.search(g):
            err.append(f"{c}: el gancho saluda o anuncia el tema")
        if not r.get("gancho2"):
            av.append(f"{c}: sin segundo gancho")
        elif norm(r["gancho2"]) == norm(g):
            err.append(f"{c}: los dos ganchos son iguales")
        p = r.get("pantalla", "")
        if n_pal(p) > 8:
            av.append(f"{c}: título en pantalla de {n_pal(p)} palabras; máximo 8")
        if p and norm(p) == norm(g):
            err.append(f"{c}: la pantalla copia el gancho")
        if b.get("cierre") and norm(b["cierre"]) == norm(g):
            err.append(f"{c}: el cierre copia el gancho")
        w = r.get("palabra", "")
        if w:
            if " " in w.strip():
                err.append(f"{c}: «{w}» tiene que ser una sola palabra")
            if w.lower() in palabras:
                err.append(f"{c}: la palabra {w} ya está en {palabras[w.lower()]}")
            palabras[w.lower()] = c
            for donde, t in (("CTA", b.get("cta", "")), ("texto", r.get("texto", ""))):
                if w.lower() not in t.lower():
                    err.append(f"{c}: el {donde} no dice la palabra {w}")
            if not r.get("cta_tiktok"):
                av.append(f"{c}: sin CTA para TikTok")
        elif re.search(r"\bcomenta\b", b.get("cta", ""), re.I) and r.get("funcion") == "registro":
            err.append(f"{c}: pide un comentario y no indica la palabra")
        todo = " ".join(partes)
        for f in re.split(r"(?<=[.!?…])\s+", todo):
            if n_pal(f) > 25:
                av.append(f"{c}: frase de {n_pal(f)} palabras («{' '.join(f.split()[:6])}…»)")
        if "—" in todo + r.get("texto", ""):
            av.append(f"{c}: raya larga")
        m = RELLENO.search(todo)
        if m:
            av.append(f"{c}: muletilla «{m[0]}»")
        if re.search(r"\[[^\]]*pendiente", todo + r.get("texto", ""), re.I):
            av.append(f"{c}: dato pendiente; no se graba hasta resolverlo")
        s = n_pal(todo) / ritmo
        if not smin <= s <= smax:
            av.append(f"{c}: {s:.0f} s estimados; en {'retención' if ret else e}, de {smin} a {smax}")
        filas.append((c, r.get("funcion", ""), a, e + (" + retención" if ret else ""), r.get("formato", ""), r.get("persona", ""), f"{s:.0f} s", w or "·"))
    n = len(d["reels"])
    for e, k in usos.items():
        if n >= 6 and k > n / 3:
            av.append(f"tanda: {k} de {n} reels con la estructura {e}; máximo un tercio")
    return err, av, filas


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archivo"); p.add_argument("--usadas", default=""); p.add_argument("--ritmo", type=float, default=4.4)
    a = p.parse_args()
    with open(a.archivo, encoding="utf-8") as f:
        d = json.load(f)
    err, av, filas = comprobar(d, [x.strip() for x in a.usadas.split(",") if x.strip()], a.ritmo)
    print("| Código | Función | Áng. | Estructura | Formato | Persona | Duración | Palabra |\n| --- | --- | --- | --- | --- | --- | --- | --- |")
    for f in filas: print("| " + " | ".join(f) + " |")
    for x in err: print("ERROR ·", x)
    for x in av: print("AVISO ·", x)
    print(f"\n{len(filas)} reels · {len(err)} errores · {len(av)} avisos")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
