# -*- coding: utf-8 -*-
"""
Stromausfall – prüft models.json ohne Blender.

    python scripts/check_models.py [models.json]

Geprüft wird:
  * Format: Felder, Längen von pos/nor/uv/idx, Indizes, höchstens 65.000 Ecken pro Teil
  * Materialnamen (nur die 12 erlaubten), höchstens 6 Teile pro Modell, Farbe #rrggbb, emit
  * Dreiecke: Anzahl stimmt, Grenze aus spez.py eingehalten, keine entarteten Dreiecke,
    Umlaufsinn passt zu den Normalen
  * Lage und Größe laut spez.py (box, tol) und die Regeln pro Art:
      frei       Grundfläche mittig um den Ursprung, Unterkante Z = 0
      wand       nichts hinter Y = 0, keine Fläche, die bei Y = 0 nach +Y zeigt
      scharnier  Ursprung am Scharnier (X ≈ 0), Unterkante Z = 0
      decke      Oberkante Z = 3,0
      zarge      symmetrisch um Y = 0 (−0,07 … +0,07)
  * UV: glas, leuchtend, tafel, schild in 0–1; buecher v in 0–1
  * Fenster: Glasfläche genau X ±1,25, Z 0,95–2,60 auf Y = 0, UV 0–1
  * Dateigröße models.json ≤ 2,5 MB
"""
import json
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import spez  # noqa: E402

HEX = re.compile(r"^#[0-9a-f]{6}$")


def _dreieck_normale(a, b, c):
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def modell_pruefen(m):
    """Gibt (fehler, hinweise, werte) zurück."""
    fehler, hinweise = [], []
    mid = m.get("id")
    info = spez.SPEZ.get(mid)
    if info is None:
        return ["unbekannte id %r" % mid], [], {}
    for k in ("id", "name", "groesse", "dreiecke", "teile"):
        if k not in m:
            fehler.append("Feld „%s“ fehlt" % k)
    teile = m.get("teile", [])
    if len(teile) > spez.MAX_MATERIALIEN:
        fehler.append("%d Teile/Materialien (höchstens %d)" % (len(teile), spez.MAX_MATERIALIEN))
    tris = 0
    mn = [math.inf] * 3
    mx = [-math.inf] * 3
    verdreht = 0
    entartet = 0
    zur_wand = 0
    mats = []
    glas_ok = False
    for t in teile:
        mat = t.get("mat")
        mats.append(mat)
        if mat not in spez.MATERIALIEN:
            fehler.append("Material %r ist nicht erlaubt" % mat)
        if not HEX.match(str(t.get("farbe", ""))):
            fehler.append("Farbe %r ist kein #rrggbb" % t.get("farbe"))
        emit = t.get("emit", 0)
        if not isinstance(emit, (int, float)) or emit < 0 or emit > 2:
            fehler.append("emit %r außerhalb 0–2" % emit)
        if mat == "leuchtend" and mid != "deckenlampe" and not (0.2 <= emit <= 2):
            fehler.append("leuchtend ohne emit 0,2–2")
        pos, nor, uv, idx = t.get("pos", []), t.get("nor", []), t.get("uv", []), t.get("idx", [])
        nv = len(pos) // 3
        if len(pos) % 3 or len(nor) != len(pos) or len(uv) != 2 * nv or len(idx) % 3:
            fehler.append("%s: Längen von pos/nor/uv/idx passen nicht" % mat)
            continue
        if nv > spez.MAX_ECKEN_PRO_TEIL:
            fehler.append("%s: %d Ecken (höchstens %d)" % (mat, nv, spez.MAX_ECKEN_PRO_TEIL))
        if idx and (max(idx) >= nv or min(idx) < 0):
            fehler.append("%s: Index außerhalb" % mat)
            continue
        if any((not isinstance(x, int)) for x in pos + nor + uv + idx):
            fehler.append("%s: keine ganzen Zahlen" % mat)
        if nor and (max(nor) > 127 or min(nor) < -127):
            fehler.append("%s: Normale außerhalb −127…127" % mat)
        P = [(pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]) for i in range(nv)]
        Nn = [(nor[3 * i], nor[3 * i + 1], nor[3 * i + 2]) for i in range(nv)]
        for p in P:
            for a in range(3):
                mn[a] = min(mn[a], p[a])
                mx[a] = max(mx[a], p[a])
        if mat in spez.UV_NULL_EINS:
            if uv and (min(uv) < -1 or max(uv) > 1001):
                fehler.append("%s: UV nicht in 0–1" % mat)
        if mat == "buecher":
            vs = uv[1::2]
            if vs and (min(vs) < -1 or max(vs) > 1001):
                fehler.append("buecher: v nicht in 0–1")
        for j in range(0, len(idx), 3):
            a, b, c = idx[j], idx[j + 1], idx[j + 2]
            g = _dreieck_normale(P[a], P[b], P[c])
            if g == (0, 0, 0):
                entartet += 1
                continue
            s = (Nn[a][0] + Nn[b][0] + Nn[c][0], Nn[a][1] + Nn[b][1] + Nn[c][1], Nn[a][2] + Nn[b][2] + Nn[c][2])
            if g[0] * s[0] + g[1] * s[1] + g[2] * s[2] < 0:
                verdreht += 1
            if info["art"] == "wand":
                lg = math.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2)
                if g[1] / lg > 0.9 and min(P[a][1], P[b][1], P[c][1]) >= -2:
                    zur_wand += 1
        tris += len(idx) // 3
        if mid == "fenster" and mat == "glas":
            xs, ys, zs = [p[0] for p in P], [p[1] for p in P], [p[2] for p in P]
            glas_ok = (min(xs) == -1250 and max(xs) == 1250 and min(zs) == 950 and max(zs) == 2600
                       and min(ys) == 0 and max(ys) == 0 and min(uv) == 0 and max(uv) == 1000
                       and len(idx) == 6)
    if tris != m.get("dreiecke"):
        fehler.append("dreiecke = %s, gezählt %d" % (m.get("dreiecke"), tris))
    if tris > info["max"]:
        fehler.append("%d Dreiecke (höchstens %d)" % (tris, info["max"]))
    if entartet:
        fehler.append("%d entartete Dreiecke" % entartet)
    if verdreht:
        hinweise.append("%d Dreiecke mit Umlaufsinn gegen die Normale" % verdreht)
    if zur_wand:
        fehler.append("%d Dreiecke zeigen bei Y = 0 in die Wand" % zur_wand)
    if mid == "fenster" and not glas_ok:
        fehler.append("Glasfläche nicht genau X ±1,25 / Z 0,95–2,60 / Y = 0 mit UV 0–1 (ein Rechteck)")
    if not tris:
        return fehler + ["keine Dreiecke"], hinweise, {}
    box = [mn[0] / 1000, mn[1] / 1000, mn[2] / 1000, mx[0] / 1000, mx[1] / 1000, mx[2] / 1000]
    gr = [round(box[3] - box[0], 3), round(box[4] - box[1], 3), round(box[5] - box[2], 3)]
    if m.get("groesse") and any(abs(a - b) > 0.0015 for a, b in zip(m["groesse"], gr)):
        fehler.append("groesse %s passt nicht zu den Ecken %s" % (m["groesse"], gr))
    # Lage laut Vorgabe
    erw = info["box"]
    tol = info["tol"]
    namen = ("x0", "y0", "z0", "x1", "y1", "z1")
    for i, e in enumerate(erw):
        if e is not None and abs(box[i] - e) > tol + 1e-9:
            fehler.append("%s = %.3f (erwartet %.3f ± %.3f)" % (namen[i], box[i], e, tol))
    art = info["art"]
    if art == "wand" and box[4] > 0.0005:
        fehler.append("ragt hinter die Wand (y1 = %.3f)" % box[4])
    if art == "frei":
        cx, cy = (box[0] + box[3]) / 2, (box[1] + box[4]) / 2
        g = max(0.01, 0.03 * max(gr[0], gr[1]))
        if abs(cx) > g or abs(cy) > g:
            fehler.append("Grundfläche nicht mittig (%.3f | %.3f)" % (cx, cy))
        if abs(box[2]) > 0.0005:
            fehler.append("Unterkante nicht auf Z = 0 (%.3f)" % box[2])
    if art == "scharnier":
        if abs(box[2]) > 0.0005:
            fehler.append("Unterkante nicht auf Z = 0 (%.3f)" % box[2])
        if box[0] < -0.02 or box[0] > 0.005:
            fehler.append("Scharnier nicht bei X = 0 (x0 = %.3f)" % box[0])
    if art == "decke" and abs(box[5] - 3.0) > 0.0005:
        fehler.append("Oberkante nicht auf Z = 3,0 (%.3f)" % box[5])
    if art == "zarge" and (abs(box[1] + box[4]) > 0.002):
        fehler.append("nicht mittig auf der Wandebene")
    werte = {"dreiecke": tris, "box": box, "groesse": gr, "mats": mats}
    return fehler, hinweise, werte


def _de(x, n=2):
    return ("%.*f" % (n, x)).replace(".", ",")


def tabelle(daten, ergebnisse):
    zeilen = ["| Modell | Name | Dreiecke | max | Größe B × T × H (m) | Materialien | Prüfung |",
              "|---|---|---:|---:|---|---|---|"]
    for mid in spez.REIHENFOLGE:
        if mid not in daten["models"]:
            continue
        m = daten["models"][mid]
        fehler, hinweise, w = ergebnisse[mid]
        gr = w.get("groesse", [0, 0, 0])
        stellen = 3 if max(gr) < 0.3 else 2
        mats = ", ".join(sorted(set(w.get("mats", []))))
        zeilen.append("| `%s` | %s | %d | %d | %s × %s × %s | %s | %s |" % (
            mid, m.get("name", ""), w.get("dreiecke", 0), spez.SPEZ[mid]["max"],
            _de(gr[0], stellen), _de(gr[1], stellen), _de(gr[2], stellen), mats,
            "ok" if not fehler else "**" + "; ".join(fehler) + "**"))
    return "\n".join(zeilen)


def alle_pruefen(daten, json_bytes=None):
    ergebnisse = {}
    gesamt = []
    if daten.get("version") != 1 or daten.get("spiel") != "stromausfall":
        gesamt.append("Kopf: version 1 und spiel „stromausfall“ erwartet")
    for mid, m in daten.get("models", {}).items():
        if m.get("id") != mid:
            gesamt.append("%s: id im Modell ist %r" % (mid, m.get("id")))
        ergebnisse[mid] = modell_pruefen(m)
    fehlen = [mid for mid in spez.REIHENFOLGE if mid not in daten.get("models", {})]
    if json_bytes is not None and json_bytes > spez.MAX_JSON_BYTES:
        gesamt.append("models.json ist %.2f MB (höchstens 2,5 MB)" % (json_bytes / 1e6))
    return ergebnisse, gesamt, fehlen


def main(argv):
    pfad = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(HIER), "models.json")
    with open(pfad, "rb") as f:
        roh = f.read()
    daten = json.loads(roh.decode("utf-8"))
    ergebnisse, gesamt, fehlen = alle_pruefen(daten, len(roh))
    print(tabelle(daten, ergebnisse))
    print()
    tris = sum(w.get("dreiecke", 0) for _, _, w in ergebnisse.values())
    print("Modelle: %d, Dreiecke gesamt: %d, models.json: %.2f MB" % (len(ergebnisse), tris, len(roh) / 1e6))
    for mid, (fehler, hinweise, _) in ergebnisse.items():
        for h in hinweise:
            print("Hinweis %s: %s" % (mid, h))
    if fehlen:
        print("Fehlen noch (%d): %s" % (len(fehlen), ", ".join(fehlen)))
    schlecht = {mid: f for mid, (f, _, _) in ergebnisse.items() if f}
    for g in gesamt:
        print("FEHLER:", g)
    for mid, f in schlecht.items():
        print("FEHLER %s: %s" % (mid, "; ".join(f)))
    return 1 if (schlecht or gesamt) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
