# -*- coding: utf-8 -*-
"""
Stromausfall – baut die Modelle in Blender (neu).

In Blender (Text-Editor → Run Script, oder über den Blender-MCP):
    import build_models
    build_models.bauen()                       # alle
    build_models.bauen(["stuhl", "fenster"])   # nur diese

Kommandozeile:
    blender -b blender/stromausfall_modelle.blend --python scripts/build_models.py -- [id,id,...] [--speichern]

Jedes Modell liegt in einer eigenen Collection mit dem Namen der id (unter „Stromausfall“ → Block).
Der Ursprung des Modells ist der Instancing-Offset der Collection; in der .blend stehen die
Modelle in einem Raster nebeneinander. Angefasst werden nur eigene Objekte (Eigenschaft
„stromausfall“) in Collections mit der Eigenschaft „stromausfall_id“.
"""
import importlib
import os
import sys

import bpy
from mathutils import Vector


def _skripte():
    f = globals().get("__file__")
    if f and os.path.isfile(f):
        return os.path.dirname(os.path.abspath(f))
    return os.path.join(os.path.expanduser("~"), "stromausfall-modelle", "scripts")


SKRIPTE = _skripte()
if SKRIPTE not in sys.path:
    sys.path.insert(0, SKRIPTE)

MODULE = ["modelle_wichtig", "modelle_verloren", "modelle_tueren", "modelle_flur", "modelle_klasse",
          "modelle_fach", "modelle_mensa", "modelle_wc", "modelle_lager"]

ABSTAND = 5.0


def laden():
    """spez, bau und alle Modell-Dateien (neu) laden; gibt das Verzeichnis id → Funktion zurück."""
    import spez
    import bau
    importlib.reload(spez)
    importlib.reload(bau)
    for name in MODULE:
        if not os.path.exists(os.path.join(SKRIPTE, name + ".py")):
            continue
        if name in sys.modules:
            importlib.reload(sys.modules[name])
        else:
            importlib.import_module(name)
    return bau.MODELLE


def _collection(name, eltern):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    if c.name not in eltern.children:
        eltern.children.link(c)
    return c


def platz(mid):
    import spez
    block = spez.SPEZ[mid]["block"]
    reihe = spez.BLOECKE.index(block)
    ids = [m for m in spez.REIHENFOLGE if spez.SPEZ[m]["block"] == block]
    return Vector((ids.index(mid) * ABSTAND, -reihe * ABSTAND, 0.0))


def bauen(ids=None):
    modelle = laden()
    import spez
    import bau
    sc = bpy.context.scene
    wurzel = _collection("Stromausfall", sc.collection)
    if ids is None:
        ids = [m for m in spez.REIHENFOLGE if m in modelle]
    bericht = []
    for mid in ids:
        if mid not in modelle:
            bericht.append({"id": mid, "fehler": "kein Bauplan"})
            continue
        info = spez.SPEZ[mid]
        coll = _collection(mid, _collection(info["block"], wurzel))
        coll["stromausfall_id"] = mid
        for o in list(coll.objects):
            if o.get("stromausfall"):
                me = o.data
                bpy.data.objects.remove(o, do_unlink=True)
                if me is not None and me.users == 0:
                    bpy.data.meshes.remove(me)
        m = bau.Modell(mid)
        modelle[mid](m)
        obj = m.fertig(coll)
        off = platz(mid)
        obj.location = off
        coll.instance_offset = off
        coll["punkte"] = {k: list(v) for k, v in m.punkte.items()}
        me = obj.data
        tris = len(me.loop_triangles)
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        bericht.append({
            "id": mid, "dreiecke": tris, "max": info["max"],
            "box": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4),
                    round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
            "mats": [mt.name for mt in me.materials],
            "zu_viel": tris > info["max"],
        })
    return bericht


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    ids = None
    for a in args:
        if not a.startswith("--"):
            ids = [x for x in a.split(",") if x]
    for zeile in bauen(ids):
        print(zeile)
    if "--speichern" in args:
        bpy.ops.wm.save_mainfile()


if __name__ == "__main__":
    main(sys.argv)
