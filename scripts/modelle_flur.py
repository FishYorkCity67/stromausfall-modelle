# -*- coding: utf-8 -*-
"""
Stromausfall – Flur: Bank, Garderobe, Jacke, Pinnwand, Feuerlöscher, Mülleimer.
(Spind und Spindtür stehen in modelle_wichtig.py.)
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from bau import T, flach_radius, ikosaeder, kreis, material, modell, rechteck, rechteck_xz

X_ACHSE = (1, 0, 0)
Y_ACHSE = (0, 1, 0)
Z_ACHSE = (0, 0, 1)


def knaeuel(m, mitte, r, mat, versatz=0):
    """Zerknülltes Papier: Ikosaeder mit unregelmäßigem Radius, flach schattiert."""
    v, f = ikosaeder()
    punkte = []
    for i, p in enumerate(v):
        s = r * (1.0 + 0.18 * math.sin(2.3 * (i + versatz)) * math.cos(1.7 * (i + versatz)))
        punkte.append((mitte[0] + p.x * s, mitte[1] + p.y * s, mitte[2] + p.z * s))
    m.netz(punkte, f, mat)


# ------------------------------------------------------------------------------
# Flurbank: Holzlatten auf zwei Rahmen aus Vierkantrohr
# ------------------------------------------------------------------------------


@modell("bank")
def bank(m):
    holz = material("holz", "eiche")
    stahl = material("metall", "anthrazit")
    # fünf Latten 6,8 cm breit, 3 cm stark, Fugen 1,5 cm
    for i in range(5):
        y0 = -0.20 + 0.083 * i
        m.quader((-0.80, y0, 0.43), (0.80, y0 + 0.068, 0.46), holz, fase=0.004, kanten="+z")
    # zwei Seitenrahmen (Rohr 4 × 4 cm) und ein Längsträger unter der mittleren Latte
    rohr = rechteck(-0.02, -0.02, 0.02, 0.02, 0.006)
    for x in (-0.62, 0.62):
        m.sweep([(x, -0.16, 0.02), (x, 0.16, 0.02), (x, 0.16, 0.41), (x, -0.16, 0.41)], rohr, stahl,
                normale=X_ACHSE, zu=True)
    m.sweep([(-0.60, 0.0, 0.41), (0.60, 0.0, 0.41)], rohr, stahl, normale=Z_ACHSE, deckel=(False, False))


# ------------------------------------------------------------------------------
# Garderobe: Hakenleiste mit 7 Doppelhaken
# ------------------------------------------------------------------------------


@modell("garderobe")
def garderobe(m):
    holz = material("holz", "buche")
    haken = material("chrom", "chrom")
    kappe = material("plastik", "schwarz")
    m.quader((-0.90, -0.02, 1.55), (0.90, 0.0, 1.65), holz, fase=0.004, kanten="-y", ohne="+y")
    for i in range(7):
        x = -0.75 + 0.25 * i
        m.quader((x - 0.012, -0.024, 1.566), (x + 0.012, -0.02, 1.636), haken, fase=0.002, kanten="-y", ohne="+y")
        # unten der lange Haken mit Kugel, oben der kurze
        m.rohr([(x, -0.022, 1.578), (x, -0.06, 1.574), (x, -0.105, 1.592)], 0.0045, 8, haken)
        m.kugel((x, -0.11, 1.595), 0.0075, 8, 3, kappe)
        m.rohr([(x, -0.022, 1.622), (x, -0.045, 1.627), (x, -0.062, 1.638)], 0.004, 8, haken, deckel=(False, True))
        # hier hängt eine Jacke (tiefster Punkt des langen Hakens)
        m.punkt("haken%d" % (i + 1), (x, -0.06, 1.574))


# ------------------------------------------------------------------------------
# Jacke am Haken: Aufhänger oben bei Y −0,06, Rücken hängt fast an der Wand
# ------------------------------------------------------------------------------

# (z, halbe Breite, Mitte in Y, halbe Tiefe)
JACKE = [(0.970, 0.190, -0.070, 0.060), (1.010, 0.192, -0.071, 0.061), (1.200, 0.195, -0.075, 0.065),
         (1.380, 0.190, -0.075, 0.068), (1.470, 0.170, -0.072, 0.062), (1.530, 0.125, -0.068, 0.050),
         (1.585, 0.065, -0.065, 0.035)]


def jacken_ring(z, w, yc, d, n=16, e=0.6):
    """Querschnitt als Superellipse, gegen den Uhrzeigersinn von oben; Punkt 12 liegt vorne in der Mitte."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        c, s = math.cos(t), math.sin(t)
        pts.append((w * math.copysign(abs(c) ** e, c), yc + d * math.copysign(abs(s) ** e, s), z))
    return pts


@modell("jacke")
def jacke(m):
    stoff = material("stoff", "dunkelblau")
    band = material("stoff", "grau")
    innen = material("stoff", "schwarz")
    zipp = material("metall", "alu")
    ringe = [jacken_ring(*s) for s in JACKE] + [[(0.0, -0.062, 1.615)]]
    mats = [band] + [stoff] * (len(ringe) - 2)
    m.loft(ringe, innen, zu=True, deckel=(True, False), glatt=60, mats=mats)
    # Ärmel hängen vorne an den Seiten herunter, unten ein Bündchen
    for sx in (-1, 1):
        m.sweep([(sx * 0.13, -0.08, 1.50), (sx * 0.172, -0.085, 1.40), (sx * 0.18, -0.09, 1.10)],
                kreis(0.044, 8), stoff, deckel=(False, False), glatt=50)
        m.sweep([(sx * 0.18, -0.09, 1.11), (sx * 0.18, -0.09, 1.075)], kreis(0.046, 8), band,
                deckel=(False, True), glatt=50, deckel_mat=innen)
    # Reißverschluss vorne in der Mitte
    pfad = [(0.0, yc - d, z) for z, w, yc, d in JACKE]
    pfad[0] = (0.0, pfad[0][1], 0.975)
    m.sweep(pfad, rechteck(-0.001, -0.004, 0.002, 0.004), zipp, normale=X_ACHSE)


# ------------------------------------------------------------------------------
# Pinnwand: Kork im Alurahmen, ein Plakat (schild), Zettel und Pinnnadeln
# ------------------------------------------------------------------------------


def blatt(m, mat, cx, cz, b, h, grad, y):
    """Flaches Blatt Papier, um die Y-Achse gedreht, Vorderseite −Y."""
    a = math.radians(grad)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(cx + dx * ca - dz * sa, y, cz + dx * sa + dz * ca)
           for dx, dz in ((-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2))]
    m.poly(pts, mat, (0, -1, 0))
    # Stelle für die Nadel: oben in der Mitte
    return (cx - (h / 2 - 0.015) * sa, cz + (h / 2 - 0.015) * ca)


@modell("pinnwand")
def pinnwand(m):
    alu = material("metall", "alu")
    kork = material("holz", "kork")
    plakat = material("schild", "reinweiss")
    papier = material("plastik", "weiss")
    gelb = material("plastik", "gelb")
    kopf = material("plastik", "rot")
    prof = [(-0.01, 0.0), (-0.01, -0.026), (-0.006, -0.03), (0.006, -0.03), (0.01, -0.026), (0.01, 0.0)]
    m.sweep(rechteck_xz(-0.79, 1.06, 0.79, 1.99, 0.0), prof, alu, normale=Y_ACHSE, zu=True, offen=True)
    m.rf("-y", -0.015, (-0.78, 0.78), (1.07, 1.98), kork)
    # Plakat (A2) – darauf legt das Spiel ein Bild
    m.rf("-y", -0.016, (-0.72, -0.30), (1.30, 1.894), plakat)
    nadeln = [(-0.705, 1.879), (-0.315, 1.879), (-0.705, 1.315), (-0.315, 1.315)]
    # Zettel (A4) und gelbe Haftnotizen
    for cx, cz, grad in ((-0.07, 1.62, 3), (0.24, 1.71, -2), (0.56, 1.47, 4)):
        nadeln.append(blatt(m, papier, cx, cz, 0.21, 0.297, grad, -0.016))
    for cx, cz, grad in ((-0.05, 1.29, -6), (0.10, 1.25, 5), (0.33, 1.30, -3)):
        blatt(m, gelb, cx, cz, 0.076, 0.076, grad, -0.016)
    nadeln += [(0.62, 1.85), (0.70, 1.18)]
    for i, (x, z) in enumerate(nadeln):
        m.zyl((x, -0.016, z), (x, -0.026, z), 0.005, 8, gelb if i % 3 == 2 else kopf, deckel=(False, True))


# ------------------------------------------------------------------------------
# Feuerlöscher im Wandhalter, Unterkante Z 0,30
# ------------------------------------------------------------------------------


@modell("feuerloescher")
def feuerloescher(m):
    rot = material("lack", "signalrot")
    schwarz = material("plastik", "schwarz")
    kopf = material("chrom", "chrom")
    hebel = material("metall", "alu")
    halter = material("metall", "dunkelgrau")
    weiss = material("plastik", "reinweiss")
    seg = 12
    k = flach_radius(1.0, seg)
    cy = -0.12
    M = T(0.0, cy, 0.0)
    # Flasche Ø 16 cm: schwarzer Fuß, roter Körper, gewölbte Schulter, Hals
    prof = [(0.0, 0.30), (0.072, 0.30), (0.08, 0.308), (0.08, 0.33), (0.08, 0.76), (0.072, 0.79), (0.05, 0.81),
            (0.022, 0.818), (0.022, 0.832)]
    mats = [schwarz, schwarz, schwarz, rot, rot, rot, rot, kopf]
    m.dreh([(r * k, z) for r, z in prof], seg, rot, M=M, glatt=40, mats=mats)
    # Wandhalter: Platte an der Wand, Steg und Spannband um die Flasche
    m.quader((-0.035, -0.006, 0.56), (0.035, 0.0, 0.76), halter, fase=0.003, kanten="-y", ohne="+y")
    m.quader((-0.02, -0.037, 0.70), (0.02, -0.006, 0.73), halter, ohne="+y")
    m.dreh([(r * k, z) for r, z in [(0.079, 0.70), (0.085, 0.70), (0.085, 0.73), (0.079, 0.73)]], seg, halter,
           M=M, glatt=40)
    # Ventilkopf mit Manometer, Tragegriff und Schlaghebel
    m.quader((-0.025, cy - 0.02, 0.832), (0.025, cy + 0.02, 0.866), kopf, fase=0.004)
    m.zyl((0.0, cy - 0.02, 0.849), (0.0, cy - 0.03, 0.849), 0.013, 10, kopf, mats=[kopf, kopf, weiss], glatt=None)
    m.stab((0.0, cy, 0.87), (-0.075, cy, 0.876), 0.008, 0.022, hebel, normale=Y_ACHSE)
    m.stab((0.0, cy, 0.885), (-0.07, cy, 0.912), 0.008, 0.02, hebel, normale=Y_ACHSE)
    # Schlauch vom Ventil an der rechten Seite herunter, Düse unten
    m.rohr([(0.025, cy, 0.848), (0.065, cy, 0.846), (0.09, cy - 0.005, 0.80), (0.092, cy - 0.01, 0.62),
            (0.09, cy - 0.012, 0.52)], 0.008, 8, schwarz)
    m.zyl((0.09, cy - 0.012, 0.52), (0.088, cy - 0.013, 0.46), 0.011, 8, schwarz, r1=0.008)


# ------------------------------------------------------------------------------
# Mülleimer: Blecheimer mit schwarzem Beutel über dem Rand, unten zwei Papierknäuel
# ------------------------------------------------------------------------------


@modell("muelleimer")
def muelleimer(m):
    blech = material("lack", "grau")
    beutel = material("plastik", "schwarz")
    papier = material("plastik", "reinweiss")
    seg = 12
    k = flach_radius(1.0, seg)
    # außen Boden und Wand, dann der Beutel: über den Rand, innen hinunter bis zum Boden
    prof = [(0.0, 0.0), (0.150, 0.0), (0.156, 0.006), (0.156, 0.355), (0.159, 0.355), (0.16, 0.39),
            (0.156, 0.40), (0.149, 0.396), (0.146, 0.06), (0.0, 0.05)]
    mats = [blech, blech, blech, beutel, beutel, beutel, beutel, beutel, beutel]
    m.dreh([(r * k, z) for r, z in prof], seg, blech, mats=mats, glatt=40)
    knaeuel(m, (0.045, 0.03, 0.082), 0.032, papier)
    knaeuel(m, (-0.05, -0.025, 0.078), 0.028, papier, versatz=5)
