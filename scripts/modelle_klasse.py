# -*- coding: utf-8 -*-
"""
Stromausfall – Klassenzimmer (Rest): Lehrerpult, Wanduhr, Klassenschrank.
(Schülertisch, Stuhl und Tafel stehen in modelle_wichtig.py.)
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from bau import R, T, flach_radius, material, modell, rechteck

Y_ACHSE = (0, 1, 0)


# ------------------------------------------------------------------------------
# Lehrerpult: Lehrer sitzt bei −Y, die Sichtblende zeigt zu den Schülern (+Y)
# ------------------------------------------------------------------------------


@modell("lehrerpult")
def lehrerpult(m):
    holz = material("holz", "buche")
    stahl = material("metall", "anthrazit")
    griff = material("chrom", "edelstahl")
    gleiter = material("plastik", "schwarz")
    # Platte 1,40 × 0,75, 3 cm stark
    m.quader((-0.70, -0.375, 0.73), (0.70, 0.375, 0.76), holz, fase=0.004, kanten="+z")
    # vier Beine (Vierkantrohr 4 × 4 cm) auf Gleitern, Zarge an den Seiten
    rohr = rechteck(-0.02, -0.02, 0.02, 0.02, 0.006)
    for x in (-0.65, 0.65):
        for y in (-0.325, 0.325):
            m.sweep([(x, y, 0.012), (x, y, 0.73)], rohr, stahl, normale=Y_ACHSE, deckel=(False, False))
            m.quader((x - 0.021, y - 0.021, 0.0), (x + 0.021, y + 0.021, 0.012), gleiter, ohne="-z +z")
        m.quader((x - 0.01, -0.305, 0.66), (x + 0.01, 0.305, 0.73), stahl, ohne="+z -y +y")
    # Sichtblende aus Holz zwischen den hinteren Beinen
    m.quader((-0.63, 0.325, 0.25), (0.63, 0.345, 0.73), holz, fase=0.004, kanten="+y", ohne="+z -x +x")
    # vorne links Zarge (Beinraum), rechts der Schubkasten
    m.quader((-0.63, -0.345, 0.69), (0.10, -0.325, 0.73), stahl, ohne="+z +x")
    m.quader((0.10, -0.325, 0.61), (0.63, 0.30, 0.73), holz, ohne="+z -y")
    m.quader((0.103, -0.345, 0.613), (0.627, -0.325, 0.727), holz, fase=0.004, kanten="-y", ohne="+y")
    # Bügelgriff
    m.rohr([(0.30, -0.345, 0.67), (0.30, -0.368, 0.67), (0.43, -0.368, 0.67), (0.43, -0.345, 0.67)], 0.005, 8, griff)


# ------------------------------------------------------------------------------
# Wanduhr Ø 0,38, Mitte Z 2,46: Gehäuse, Ziffernblatt (schild) und Zeiger – stehen geblieben um 10:10:30
# ------------------------------------------------------------------------------


def zeiger(m, mat, grad, laenge, schwanz, b0, b1, y, zm):
    """Flacher Zeiger, grad im Uhrzeigersinn ab 12 Uhr, Vorderseite −Y."""
    a = math.radians(grad)
    d = (math.sin(a), math.cos(a))                 # Richtung in (x, z)
    q = (math.cos(a), -math.sin(a))                # quer dazu
    pts = []
    for s, b in ((-schwanz, -b0), (laenge, -b1), (laenge, b1), (-schwanz, b0)):
        pts.append((d[0] * s + q[0] * b / 2, y, zm + d[1] * s + q[1] * b / 2))
    m.poly(pts, mat, (0, -1, 0))


@modell("wanduhr")
def wanduhr(m):
    gehaeuse = material("plastik", "schwarz")
    blatt = material("schild", "reinweiss")
    schwarz = material("lack", "schwarz")
    rot = material("lack", "signalrot")
    seg = 16
    k = flach_radius(1.0, seg)
    zm = 2.46
    M = T(0.0, 0.0, zm) @ R(90, "X")                # lokale Z-Achse → −Y (aus der Wand heraus)
    # Gehäusering (r, Abstand von der Wand); das Ziffernblatt liegt 2 cm vor der Wand
    prof = [(0.176, 0.0), (0.19, 0.012), (0.19, 0.05), (0.185, 0.058), (0.176, 0.06), (0.168, 0.057),
            (0.168, 0.02)]
    m.dreh([(r * k, z) for r, z in prof], seg, gehaeuse, M=M, glatt=40)
    rb = 0.168 * k
    kreis_pts = [(rb * math.cos(math.pi / seg + 2 * math.pi * i / seg), -0.02,
                  zm + rb * math.sin(math.pi / seg + 2 * math.pi * i / seg)) for i in range(seg)]
    m.poly(kreis_pts, blatt, (0, -1, 0))
    # Zeiger: Stunde, Minute, Sekunde, Mittelkappe
    zeiger(m, schwarz, 305, 0.085, 0.02, 0.014, 0.010, -0.023, zm)
    zeiger(m, schwarz, 63, 0.135, 0.025, 0.012, 0.007, -0.025, zm)
    zeiger(m, rot, 180, 0.14, 0.04, 0.004, 0.004, -0.027, zm)
    m.zyl((0.0, -0.02, zm), (0.0, -0.029, zm), 0.007, 8, rot, deckel=(False, True), glatt=None)


# ------------------------------------------------------------------------------
# Klassenschrank 2,00 × 0,50 × 1,09 mit zwei Schiebetüren
# ------------------------------------------------------------------------------


@modell("schrank")
def schrank(m):
    korpus = material("holz", "lichtgrau")
    front = material("holz", "buche")
    sockel = material("metall", "anthrazit")
    griff = material("metall", "alu")
    schloss = material("chrom", "chrom")
    # Seiten 19 mm bis zum Boden, Deckplatte 25 mm, Boden 2 cm über dem 6-cm-Sockel, Rückwand
    for x0, x1 in ((-1.0, -0.981), (0.981, 1.0)):
        m.quader((x0, -0.25, 0.0), (x1, 0.25, 1.065), korpus, fase=0.003, kanten="-y +y", ohne="-z +z")
    m.quader((-1.0, -0.25, 1.065), (1.0, 0.25, 1.09), front, fase=0.004, kanten="+z")
    m.quader((-0.981, -0.25, 0.06), (0.981, 0.24, 0.08), korpus, ohne="-x +x -z")
    m.rf("+y", 0.25, (-0.981, 0.981), (0.06, 1.065), korpus)
    m.quader((-0.981, -0.22, 0.0), (0.981, -0.20, 0.06), sockel, ohne="-x +x -z +y")
    # vordere Schiebetür links, hintere rechts (Überlappung in der Mitte)
    m.quader((-0.979, -0.245, 0.085), (0.015, -0.227, 1.06), front, fase=0.003, kanten="-y", ohne="+y")
    m.quader((-0.015, -0.225, 0.085), (0.979, -0.207, 1.06), front, fase=0.003, kanten="-y", ohne="+y")
    # Griffleisten an den Außenkanten, Schloss an der vorderen Tür
    m.quader((-0.955, -0.248, 0.50), (-0.935, -0.245, 0.70), griff, fase=0.002, kanten="-y", ohne="+y")
    m.quader((0.935, -0.228, 0.50), (0.955, -0.225, 0.70), griff, fase=0.002, kanten="-y", ohne="+y")
    m.zyl((-0.004, -0.245, 0.98), (-0.004, -0.25, 0.98), 0.009, 8, schloss, deckel=(False, True), glatt=None)
