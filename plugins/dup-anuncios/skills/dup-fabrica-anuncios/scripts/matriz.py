#!/usr/bin/env python3
"""Valida y multiplica tandas de anuncios. Solo biblioteca estándar.

  python3 matriz.py validar tanda.json            comprueba la tanda e imprime la tabla
  python3 matriz.py multiplicar tanda.json --angulo 5 --formatos 01,28,43 [--n 10]
                                                  combinaciones con 2+ piezas distintas entre sí
"""
import argparse, itertools, json, re, sys

NIVELES = ["inconsciente", "problema", "solucion", "producto", "oferta"]
RANGO = {"inconsciente": (1, 20), "problema": (1, 20), "solucion": (21, 38), "producto": (39, 53), "oferta": (54, 69)}
CODIGO = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*-(cap|rea|plc|ven)-(vid|est|car|ani|txt)-\d{2}-g[1-9]$")


def num(x):
    return int(str(x).strip())


def distintas(a, b, claves):
    return sum(str(a[k]) != str(b[k]) for k in claves)


def validar(d):
    err, av = [], []
    pz, ads = d["piezas"], d["anuncios"]
    por_nivel = {n: 0 for n in NIVELES}
    vistos = {"angulo": {}, "formato": {}, "codigo": {}, "cierre": {}}
    for i, a in enumerate(ads, 1):
        c = a.get("codigo", f"fila {i}")
        falta = [k for k in ("codigo", "nivel", "angulo", "formato", "gancho", "cuerpo", "cierre") if a.get(k) in (None, "")]
        if falta:
            err.append(f"{c}: falta {', '.join(falta)}"); continue
        if not CODIGO.match(c):
            err.append(f"{c}: el código no sigue proyecto-accion-formato-NN-gN")
        if a["nivel"] not in NIVELES:
            err.append(f"{c}: nivel «{a['nivel']}» no existe"); continue
        por_nivel[a["nivel"]] += 1
        n = num(a["angulo"])
        lo, hi = RANGO[a["nivel"]]
        if not (lo <= n <= hi or 70 <= n <= 78):
            err.append(f"{c}: el ángulo {n:02d} no es del nivel {a['nivel']}")
        for k in vistos:
            v = f"{n:02d}" if k == "angulo" else str(a[k])
            if v in vistos[k]:
                (av if k == "cierre" else err).append(f"{c}: repite {k} {v} (ya en {vistos[k][v]})")
            vistos[k].setdefault(v, c)
        g, b, z = (pz[t].get(a[k]) for t, k in (("ganchos", "gancho"), ("cuerpos", "cuerpo"), ("cierres", "cierre")))
        for k, p in (("gancho", g), ("cuerpo", b), ("cierre", z)):
            if not p:
                err.append(f"{c}: la pieza {a[k]} no existe")
        for k, p in (("gancho", g), ("cuerpo", b)):
            if p and num(p["angulo"]) != n:
                err.append(f"{c}: el {k} {a[k]} es del ángulo {p['angulo']}, no del {n:02d}")
        if g and not g.get("pantalla"):
            err.append(f"{c}: el gancho {a['gancho']} no tiene título en pantalla")
        if g and len(g["texto"].split()) > 20:
            av.append(f"{c}: gancho de {len(g['texto'].split())} palabras; en 3 s caben unas 10-12")
        if b:
            for k in ("prueba", "objecion"):
                if not isinstance(b.get(k), str) or not b[k].strip():
                    err.append(f"{c}: el cuerpo {a['cuerpo']} necesita exactamente una {k}")
        for p in (g, b, z):
            if p and "pendiente]" in p["texto"].lower():
                av.append(f"{c}: lleva un dato pendiente; no se produce hasta resolverlo")
                break
    objetivo = d.get("por_nivel", 2)
    for n, k in por_nivel.items():
        if k != objetivo:
            (av if d.get("reparto_libre") else err).append(f"nivel {n}: {k} anuncios, objetivo {objetivo}")
    return err, av


def tabla(d):
    print("| Código | Nivel | Áng. | Formato | Gancho | Cuerpo | Cierre |\n| --- | --- | --- | --- | --- | --- | --- |")
    for a in d["anuncios"]:
        print("| " + " | ".join(str(a.get(k, "")) for k in ("codigo", "nivel", "angulo", "formato", "gancho", "cuerpo", "cierre")) + " |")


def multiplicar(d, angulo, formatos, n):
    pz = d["piezas"]
    H = [k for k, v in pz["ganchos"].items() if num(v["angulo"]) == angulo]
    B = [k for k, v in pz["cuerpos"].items() if num(v["angulo"]) == angulo]
    C = list(pz["cierres"])
    if not (H and B and C and formatos):
        sys.exit(f"Faltan piezas del ángulo {angulo:02d}: {len(H)} ganchos, {len(B)} cuerpos, {len(C)} cierres")
    claves = ("gancho", "cuerpo", "cierre", "formato")
    todas = [dict(zip(claves, x)) for x in itertools.product(H, B, C, formatos)]
    # Orden diagonal: usa cuanto antes piezas que aún no han salido.
    pool, sel, uso = todas[:], [], {}
    while pool and (n is None or len(sel) < n):
        x = min(pool, key=lambda c: sum(uso.get((k, c[k]), 0) for k in claves))
        sel.append(x)
        for k in claves:
            uso[(k, x[k])] = uso.get((k, x[k]), 0) + 1
        pool = [c for c in pool if distintas(c, x, claves) >= 2]
    return len(todas), sel


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modo", choices=["validar", "multiplicar"]); p.add_argument("archivo")
    p.add_argument("--angulo", type=int); p.add_argument("--formatos", default=""); p.add_argument("--n", type=int)
    a = p.parse_args()
    with open(a.archivo, encoding="utf-8") as f:
        d = json.load(f)
    if a.modo == "validar":
        err, av = validar(d); tabla(d)
        for t, l in (("ERROR", err), ("AVISO", av)):
            for x in l: print(f"{t} · {x}")
        print(f"\n{len(d['anuncios'])} anuncios · {len(err)} errores · {len(av)} avisos")
        sys.exit(1 if err else 0)
    if a.angulo is None: p.error("multiplicar necesita --angulo")
    total, sel = multiplicar(d, a.angulo, [x.strip() for x in a.formatos.split(",") if x.strip()], a.n)
    print("| # | Gancho | Cuerpo | Cierre | Formato |\n| --- | --- | --- | --- | --- |")
    for i, x in enumerate(sel, 1):
        print(f"| {i} | {x['gancho']} | {x['cuerpo']} | {x['cierre']} | {x['formato']} |")
    print(f"\n{total} combinaciones posibles · {len(sel)} elegidas, todas con 2 o más piezas distintas entre sí")


if __name__ == "__main__":
    main()
