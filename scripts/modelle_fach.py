# -*- coding: utf-8 -*-
"""
Stromausfall – Fachräume: Bio-Labor, Computerraum, Lehrerzimmer.
laborbank, hocker, skelett, aquarium, monitor, tastatur, pc, serverschrank, tisch_gross, kaffeemaschine,
theke, postfaecher.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from bau import (R, S, T, becken, flach_radius, kreis, material, modell, platte3d, platte_mit_ausschnitt,
                 rechteck, richtung, ring)

X_ACHSE = (1, 0, 0)
Y_ACHSE = (0, 1, 0)
Z_ACHSE = (0, 0, 1)


def front(m, x0, x1, z0, z1, y_vorne, dicke, mat, fase=0.004):
    """Tür- oder Schubladenfront, Vorderkanten gefast."""
    m.quader((x0, y_vorne, z0), (x1, y_vorne + dicke, z1), mat, fase=fase, kanten="-y", ohne="+y")


def griff_quer(m, cx, z, y_front, mat, b=0.12):
    m.quader((cx - b / 2, y_front - 0.015, z - 0.006), (cx + b / 2, y_front, z + 0.006), mat, ohne="+y")


def griff_hoch(m, x, z0, z1, y_front, mat):
    m.quader((x - 0.006, y_front - 0.015, z0), (x + 0.006, y_front, z1), mat, ohne="+y")


def unterschrank_fronten(m, einteilung, y_front, z0, z1, mat, griff_mat):
    """einteilung: [(x0, x1, art)], art = "schub3", "tuer2", "tuer_l", "tuer_r", "voll" (Geschirrspüler).
    Fugen 3 mm, Fronten 15 mm stark, Griffe aus griff_mat."""
    for x0, x1, art in einteilung:
        if art == "schub3":
            h = (z1 - z0) / 3
            for i in range(3):
                a, b = round(z0 + i * h + 0.003, 3), round(z0 + (i + 1) * h - 0.002, 3)
                front(m, x0 + 0.003, x1 - 0.003, a, b, y_front, 0.015, mat)
                griff_quer(m, (x0 + x1) / 2, b - 0.04, y_front, griff_mat)
        elif art == "tuer2":
            xm = round((x0 + x1) / 2, 3)
            front(m, x0 + 0.003, xm - 0.002, z0 + 0.003, z1 - 0.003, y_front, 0.015, mat)
            front(m, xm + 0.002, x1 - 0.003, z0 + 0.003, z1 - 0.003, y_front, 0.015, mat)
            griff_hoch(m, xm - 0.035, z1 - 0.17, z1 - 0.05, y_front, griff_mat)
            griff_hoch(m, xm + 0.035, z1 - 0.17, z1 - 0.05, y_front, griff_mat)
        elif art in ("tuer_l", "tuer_r"):
            front(m, x0 + 0.003, x1 - 0.003, z0 + 0.003, z1 - 0.003, y_front, 0.015, mat)
            x = x1 - 0.045 if art == "tuer_l" else x0 + 0.045
            griff_hoch(m, x, z1 - 0.22, z1 - 0.05, y_front, griff_mat)
        elif art == "voll":
            front(m, x0 + 0.003, x1 - 0.003, z0 + 0.003, z1 - 0.003, y_front, 0.015, mat)
            griff_quer(m, (x0 + x1) / 2, z1 - 0.04, y_front, griff_mat, b=0.30)


# ------------------------------------------------------------------------------
# Bio-Labor
# ------------------------------------------------------------------------------


@modell("laborbank")
def laborbank(m):
    platte = material("plastik", "schwarz")
    korpus = material("lack", "reinweiss")
    stahl = material("metall", "edelstahl")
    chrom = material("chrom", "chrom")
    gelb = material("plastik", "gelb")
    sockel = material("plastik", "dunkelgrau")
    # Unterschrank mit Sockel, vorne Schubladen und Türen
    m.quader((-1.28, -0.37, 0.10), (1.28, 0.38, 0.87), korpus, ohne="-y +z -z")
    m.quader((-1.28, -0.33, 0.0), (1.28, 0.36, 0.10), sockel, ohne="+z -z")
    unterschrank_fronten(m, [(-1.28, -0.64, "schub3"), (-0.64, 0.0, "tuer2"), (0.0, 0.64, "tuer2"),
                             (0.64, 1.28, "tuer2")], -0.385, 0.10, 0.87, korpus, chrom)
    # schwarze Platte mit Ausschnitt fürs Becken (rechts), Edelstahlbecken mit Abfluss
    loch = (0.78, -0.25, 1.14, 0.15)
    platte_mit_ausschnitt(m, (-1.30, -0.40, 0.87), (1.30, 0.40, 0.90), loch, platte)
    becken(m, loch, 0.90, 0.70, stahl)
    m.zyl((0.96, -0.05, 0.70), (0.96, -0.05, 0.701), 0.025, 10, sockel, deckel=(False, True), glatt=None)
    # Medienkanal hinten mit Steckdosen und zwei Gashähnen (gelbe Griffe)
    m.quader((-1.30, 0.30, 0.90), (1.30, 0.40, 1.02), stahl, fase=0.004, kanten="-y +z", ohne="-z")
    for x in (-1.10, -0.35, 0.45):
        m.quader((x - 0.045, 0.295, 0.935), (x + 0.045, 0.30, 0.985), korpus, ohne="+y")
        for dx in (-0.022, 0.022):
            m.rf("-y", 0.294,(x + dx - 0.008, x + dx + 0.008), (0.952, 0.968), sockel)
    for x in (-0.75, 0.10):
        m.zyl((x, 0.30, 0.95), (x, 0.255, 0.95), 0.012, 8, chrom, deckel=(False, True))
        m.zyl((x, 0.255, 0.95), (x, 0.215, 0.945), 0.006, 8, chrom, deckel=(False, True))
        m.zyl((x, 0.27, 0.95), (x, 0.27, 0.966), 0.005, 8, chrom, deckel=(False, False))
        m.stab((x - 0.03, 0.27, 0.97), (x + 0.03, 0.27, 0.97), 0.012, 0.01, gelb)
    # Schwanenhals-Wasserhahn hinter dem Becken
    m.zyl((0.96, 0.27, 0.90), (0.96, 0.27, 0.93), 0.025, 10, chrom, deckel=(False, True))
    m.rohr([(0.96, 0.27, 0.93), (0.96, 0.27, 1.12), (0.96, 0.25, 1.17), (0.96, 0.19, 1.19), (0.96, 0.13, 1.16),
            (0.96, 0.115, 1.09)], 0.011, 8, chrom, deckel=(False, True))
    m.stab((0.96, 0.27, 1.00), (1.04, 0.27, 1.00), 0.012, 0.012, chrom)


@modell("hocker")
def hocker(m):
    sitz = material("holz", "buche")
    stahl = material("metall", "anthrazit")
    gleiter = material("plastik", "schwarz")
    seg = 16
    k = flach_radius(1.0, seg)
    prof = [(0.0, 0.59), (0.155, 0.59), (0.17, 0.598), (0.17, 0.612), (0.162, 0.62), (0.0, 0.62)]
    m.dreh([(r * k, z) for r, z in prof], seg, sitz, glatt=40)
    m.quader((-0.08, -0.08, 0.575), (0.08, 0.08, 0.59), stahl, ohne="+z")
    # vier gespreizte Beine aus Rundrohr, Fußring, Gleiter
    for i in range(4):
        a = math.radians(45 + 90 * i)
        ca, sa = math.cos(a), math.sin(a)
        m.rohr([(0.20 * ca, 0.20 * sa, 0.012), (0.09 * ca, 0.09 * sa, 0.575)], 0.011, 8, stahl,
               schnitt=(Z_ACHSE, Z_ACHSE))
        m.zyl((0.20 * ca, 0.20 * sa, 0.0), (0.20 * ca, 0.20 * sa, 0.012), 0.013, 8, gleiter, deckel=(False, True))
    rf = 0.20 - 0.11 * (0.22 - 0.012) / (0.575 - 0.012)
    m.rohr([(rf * math.cos(math.radians(45 * j + 45)), rf * math.sin(math.radians(45 * j + 45)), 0.22)
            for j in range(8)], 0.009, 8, stahl, zu=True)


# --- Skelett auf rollbarem Ständer -------------------------------------------------


def knochen(m, p0, p1, re, rm, mat, seg=6):
    """Röhrenknochen von p0 nach p1: dicke Enden (re), schlanker Schaft (rm)."""
    M, L = richtung(p0, p1)
    prof = [(0.0, 0.0), (re, 0.06 * L), (rm, 0.24 * L), (rm, 0.76 * L), (re, 0.94 * L), (0.0, L)]
    m.dreh(prof, seg, mat, M=M, glatt=60)


def wirbelsaeule_y(z):
    """S-Kurve der Wirbelsäule (Y abhängig von Z): Lende vorne, Brust hinten, Hals vorne."""
    stuetz = [(0.98, -0.03), (1.10, -0.045), (1.22, -0.025), (1.34, -0.008), (1.46, -0.02), (1.60, -0.04)]
    for (za, ya), (zb, yb) in zip(stuetz, stuetz[1:]):
        if z <= zb:
            t = max(0.0, (z - za) / (zb - za))
            return ya + (yb - ya) * t
    return stuetz[-1][1]


@modell("skelett")
def skelett(m):
    knoch = material("plastik", "elfenbein")
    stand = material("metall", "alu")
    schwarz = material("plastik", "schwarz")
    # --- Ständer: vier Arme mit Rollen, Säule hinter der Wirbelsäule, oben ein Haken in den Schädel
    ys = 0.05
    for i in range(4):
        a = math.radians(45 + 90 * i)
        ende = (0.31 * math.cos(a), ys + 0.31 * math.sin(a), 0.05)
        m.stab((0.0, ys, 0.05), ende, 0.04, 0.025, stand)
        m.kugel((ende[0], ende[1], 0.022), 0.022, 6, 3, schwarz)
    m.zyl((0.0, ys, 0.035), (0.0, ys, 0.09), 0.035, 8, stand, deckel=(False, True))
    m.zyl((0.0, ys, 0.09), (0.0, ys, 1.80), 0.012, 8, stand, deckel=(False, False))
    m.rohr([(0.0, ys, 1.79), (0.0, ys, 1.86), (0.0, -0.06, 1.86), (0.0, -0.06, 1.825)], 0.006, 8, stand)
    m.stab((0.0, ys, 1.0), (0.0, -0.01, 1.0), 0.03, 0.012, stand)
    # --- Schädel: Hirnschale, Gesicht mit dunklen Augenhöhlen, Unterkiefer
    m.dreh([(0.0, -0.06), (0.058, -0.05), (0.075, -0.01), (0.072, 0.035), (0.05, 0.07), (0.0, 0.085)], 8, knoch,
           M=T(0.0, -0.06, 1.745) @ S(1.0, 1.25, 1.0), glatt=60)
    m.quader((-0.05, -0.165, 1.645), (0.05, -0.10, 1.745), knoch, fase=0.008, kanten="-y y")
    for sx in (-1, 1):
        m.poly([(sx * 0.026 + 0.014 * math.cos(math.radians(60 * j)), -0.166,
                 1.718 + 0.012 * math.sin(math.radians(60 * j))) for j in range(6)], schwarz, (0, -1, 0))
    m.poly([(-0.008, -0.166, 1.685), (0.008, -0.166, 1.685), (0.0, -0.166, 1.703)], schwarz, (0, -1, 0))
    m.rf("-y", -0.166, (-0.032, 0.032), (1.656, 1.662), schwarz)
    m.sweep([(-0.05, -0.09, 1.66), (-0.045, -0.155, 1.62), (0.045, -0.155, 1.62), (0.05, -0.09, 1.66)],
            rechteck(-0.006, -0.012, 0.006, 0.012), knoch, normale=Z_ACHSE)
    # --- Wirbelsäule: 12 Wirbel, Becken, Brustbein, Rippen
    for i, z in enumerate((1.03, 1.075, 1.12, 1.165, 1.21, 1.255, 1.305, 1.355, 1.405, 1.455, 1.51, 1.56)):
        b = 0.026 if i < 5 else (0.022 if i < 10 else 0.016)
        y = wirbelsaeule_y(z)
        m.quader((-b, y - 0.018, z - 0.016), (b, y + 0.018, z + 0.016), knoch)
    becken_pfad = [(0.10 * math.cos(t), -0.05 + 0.07 * math.sin(t), 0.96 + 0.03 * math.sin(t))
                   for t in (2 * math.pi * j / 8 for j in range(8))]
    m.sweep(becken_pfad, kreis(0.016, 6), knoch, zu=True, glatt=60)
    m.quader((-0.035, -0.045, 0.95), (0.035, 0.0, 1.02), knoch)
    m.quader((-0.016, -0.214, 1.32), (0.016, -0.198, 1.47), knoch)

    def seite():
        # Darmbeinschaufel (schräg nach vorne außen gedreht), Rippen, Schlüsselbein, Schulterblatt
        platte3d(m, [(0.045, -0.005, 0.96), (0.123, -0.083, 0.95), (0.137, -0.097, 1.05), (0.066, -0.026, 1.09)],
                 0.012, knoch)
        for z0, w in ((1.47, 0.10), (1.41, 0.125), (1.35, 0.14), (1.29, 0.135)):
            ys_ = wirbelsaeule_y(z0)
            # untere Rippen laufen vorne wieder hoch zum Brustbein (Rippenbogen)
            m.sweep([(0.02, ys_ + 0.005, z0), (0.75 * w, ys_ + 0.02, z0 - 0.01), (w, ys_ - 0.06, z0 - 0.03),
                     (0.8 * w, ys_ - 0.15, z0 - 0.06), (0.016, -0.204, max(z0 - 0.08, 1.33))],
                    rechteck(-0.004, -0.008, 0.004, 0.008), knoch, deckel=(False, False), glatt=60)
        m.rohr([(0.02, -0.196, 1.49), (0.10, -0.15, 1.52), (0.175, -0.08, 1.52)], 0.008, 6, knoch)
        platte3d(m, [(0.05, 0.012, 1.48), (0.16, -0.01, 1.50), (0.08, 0.018, 1.32)], 0.008, knoch)
        # Arm: Oberarm, Unterarm, Hand (hängt seitlich, Handfläche zum Oberschenkel)
        knochen(m, (0.185, -0.04, 1.50), (0.21, -0.04, 1.20), 0.022, 0.013, knoch)
        knochen(m, (0.21, -0.04, 1.20), (0.225, -0.08, 0.955), 0.018, 0.011, knoch)
        platte3d(m, [(0.228, -0.065, 0.95), (0.228, -0.10, 0.95), (0.228, -0.115, 0.86), (0.228, -0.11, 0.77),
                     (0.228, -0.07, 0.77), (0.228, -0.06, 0.86)], 0.02, knoch)
        # Bein: Oberschenkel, Schienbein, Fuß
        knochen(m, (0.085, -0.06, 0.95), (0.10, -0.07, 0.54), 0.027, 0.015, knoch)
        knochen(m, (0.10, -0.07, 0.54), (0.105, -0.05, 0.11), 0.025, 0.014, knoch)
        platte3d(m, [(0.08, -0.02, 0.10), (0.125, -0.02, 0.10), (0.155, -0.19, 0.10), (0.15, -0.25, 0.10),
                     (0.09, -0.25, 0.10), (0.082, -0.17, 0.10)], 0.03, knoch, oben=Z_ACHSE)
    m.beidseitig_x(seite)


# --- Aquarium auf Unterschrank -----------------------------------------------------


def pflanze(m, x, y, z, h, mat, n=3, drehung=0.0):
    """Wasserpflanze aus n gebogenen Blättern (beidseitige Flächen)."""
    for j in range(n):
        a = math.radians(drehung + 360.0 / n * j)
        dx, dy = math.cos(a), math.sin(a)
        qx, qy = -dy, dx
        hj = h * (1.0 - 0.18 * j)
        p1 = (x + dx * 0.02, y + dy * 0.02, z + hj * 0.5)
        p2 = (x + dx * 0.07, y + dy * 0.07, z + hj)
        b = 0.016
        pts = [(x - qx * b / 3, y - qy * b / 3, z), (x + qx * b / 3, y + qy * b / 3, z),
               (p1[0] + qx * b, p1[1] + qy * b, p1[2]), p2, (p1[0] - qx * b, p1[1] - qy * b, p1[2])]
        m.flaeche(pts, mat, beidseitig=True)


def fisch(m, ort, grad, mat, laenge=0.065):
    """Kleiner Fisch, seitlich flach, schwimmt in Richtung grad (um Z, 0 = +X)."""
    a = math.radians(grad)
    d = (math.cos(a), math.sin(a), 0.0)
    p0 = (ort[0] - d[0] * laenge / 2, ort[1] - d[1] * laenge / 2, ort[2])
    p1 = (ort[0] + d[0] * laenge / 2, ort[1] + d[1] * laenge / 2, ort[2])
    M, L = richtung(p0, p1)
    M = M @ S(0.45, 1.0, 1.0)
    m.dreh([(0.0, 0.0), (0.009, 0.012), (0.014, 0.03), (0.011, 0.05), (0.0, L)], 6, mat, M=M, glatt=60)
    m.flaeche([(0.0, 0.0, 0.006), (0.0, 0.016, -0.016), (0.0, -0.016, -0.016)], mat, beidseitig=True, M=M)
    m.flaeche([(0.0, 0.012, 0.02), (0.0, 0.024, 0.03), (0.0, 0.012, 0.042)], mat, beidseitig=True, M=M)


@modell("aquarium")
def aquarium(m):
    holz = material("holz", "nuss")
    glas = material("glas", "#cfe6e4", "aquarium", alpha=0.18)
    wasser = material("leuchtend", "tuerkis", "aquarium_wasser", emit=0.5)
    schwarz = material("plastik", "schwarz")
    gruen = material("plastik", "gruen")
    orange = material("plastik", "orange")
    # Unterschrank 2,00 × 0,58 × 0,90 mit drei Türen und Sockel
    m.quader((-1.0, -0.272, 0.08), (1.0, 0.29, 0.90), holz, fase=0.004, kanten="+z", ohne="-y -z")
    m.quader((-0.98, -0.25, 0.0), (0.98, 0.27, 0.08), schwarz, ohne="+z -z")
    for x0, x1 in ((-0.997, -0.336), (-0.330, 0.330), (0.336, 0.997)):
        front(m, x0, x1, 0.083, 0.897, -0.29, 0.018, holz)
        xk = x1 - 0.05 if x1 < 0.5 else x0 + 0.05
        m.zyl((xk, -0.29, 0.80), (xk, -0.31, 0.80), 0.012, 8, schwarz, deckel=(False, True), glatt=None)
    # Becken 1,80 × 0,47 × 0,65: schwarze Rahmen oben und unten, Glas vorne und an den Seiten
    pfad = [(-0.89, -0.225, 0.0), (0.89, -0.225, 0.0), (0.89, 0.225, 0.0), (-0.89, 0.225, 0.0)]
    for z0, z1 in ((0.90, 0.94), (1.51, 1.55)):
        m.sweep(pfad, rechteck(-0.01, z0, 0.01, z1, 0.003), schwarz, normale=Z_ACHSE, zu=True)
    m.rf("-y", -0.233, (-0.89, 0.89), (0.94, 1.51), glas)
    m.rf("-x", -0.898, (-0.225, 0.225), (0.94, 1.51), glas)
    m.rf("+x", 0.898, (-0.225, 0.225), (0.94, 1.51), glas)
    m.rf("+y", 0.233, (-0.89, 0.89), (0.94, 1.51), schwarz)
    # Wasser: leuchtende Innenwände, Wasseroberfläche von unten, Lichtleiste unter der Abdeckung
    m.rf("-y", 0.222, (-0.886, 0.886), (0.96, 1.50), wasser)
    m.rf("+x", -0.886, (-0.222, 0.222), (0.96, 1.50), wasser)
    m.rf("-x", 0.886, (-0.222, 0.222), (0.96, 1.50), wasser)
    m.rf("-z", 1.50, (-0.886, 0.886), (-0.222, 0.222), wasser)
    m.quader((-0.90, -0.235, 1.55), (0.90, 0.235, 1.60), schwarz, fase=0.004, kanten="+z", ohne="-z")
    m.rf("-z", 1.548, (-0.80, 0.80), (-0.04, 0.04), wasser)
    # Kies, Pflanzen, fünf Fische
    m.quader((-0.886, -0.222, 0.94), (0.886, 0.222, 0.975), schwarz, ohne="-z")
    for x, y, h, w in ((-0.78, 0.14, 0.38, 10), (-0.55, 0.16, 0.26, 70), (-0.32, 0.15, 0.42, 30),
                       (0.02, 0.17, 0.30, 100), (0.30, 0.13, 0.45, 50), (0.58, 0.16, 0.33, 20),
                       (0.80, 0.08, 0.40, 80), (-0.80, -0.12, 0.18, 0)):
        pflanze(m, x, y, 0.975, h, gruen, drehung=w)
    for ort, grad in (((-0.45, -0.05, 1.22), 10), ((-0.15, 0.04, 1.33), 195), ((0.20, -0.08, 1.15), 170),
                      ((0.45, 0.02, 1.38), -15), ((0.62, -0.10, 1.26), 200)):
        fisch(m, ort, grad, orange)


# ------------------------------------------------------------------------------
# Computerraum
# ------------------------------------------------------------------------------


@modell("monitor")
def monitor(m):
    gehaeuse = material("plastik", "schwarz")
    bild = material("chrom", "#1d2126", "bildschirm")
    led = material("leuchtend", "#4aa8ff", "led_blau", emit=1.0)
    fuss = material("metall", "dunkelgrau")
    z0, z1 = 0.10, 0.41
    # Panel mit dunkler Bildschirmfläche (chrom) und Betriebs-LED unten rechts
    m.quader((-0.24, -0.012, z0), (0.24, 0.008, z1), gehaeuse, fase=0.004)
    m.rf("-y", -0.013, (-0.232, 0.232), (z0 + 0.016, z1 - 0.008), bild)
    m.rf("-y", -0.013, (0.212, 0.216), (z0 + 0.006, z0 + 0.010), led)
    m.quader((-0.15, 0.008, 0.17), (0.15, 0.035, 0.36), gehaeuse, fase=0.006, ohne="-y")
    # Hals und Fuß
    m.stab((0.0, 0.085, 0.012), (0.0, 0.035, 0.26), 0.015, 0.05, fuss, normale=X_ACHSE)
    m.loft([ring(-0.12, -0.03, 0.12, 0.15, 0.03, 0.0, seg=2), ring(-0.12, -0.03, 0.12, 0.15, 0.03, 0.008, seg=2),
            ring(-0.12, -0.03, 0.12, 0.15, 0.03, 0.012, seg=2, einzug=0.004)], fuss, zu=True,
           deckel=(False, True), auto=False)


# Tastatur: (Reihe, [Breite in Einheiten; negativ = Lücke]) – deutsches Layout, vereinfacht
TASTEN_HAUPT = [
    (0, [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25]),
    (1, [1.25] + [1] * 11 + [2.75]),
    (2, [1.75] + [1] * 12 + [1.25]),
    (3, [1.5] + [1] * 12 + [1.5]),
    (4, [1] * 13 + [2]),
    (5, [1, -1, 1, 1, 1, 1, -0.5, 1, 1, 1, 1, -0.5, 1, 1, 1, 1]),
]
TASTEN_NAV = [(0, [1, 1, 1]), (1, [-1, 1]), (3, [1, 1, 1]), (4, [1, 1, 1]), (5, [1, 1, 1])]
# Ziffernblock: (Reihe, x in Einheiten, Breite, Höhe in Reihen)
TASTEN_ZIFFERN = [(4, 0, 1, 1), (4, 1, 1, 1), (4, 2, 1, 1), (4, 3, 1, 1),
                  (3, 0, 1, 1), (3, 1, 1, 1), (3, 2, 1, 1), (2, 3, 1, 2),
                  (2, 0, 1, 1), (2, 1, 1, 1), (2, 2, 1, 1),
                  (1, 0, 1, 1), (1, 1, 1, 1), (1, 2, 1, 1), (0, 3, 1, 2),
                  (0, 0, 2, 1), (0, 2, 1, 1)]


@modell("tastatur")
def tastatur(m):
    koerper = material("plastik", "schwarz")
    tasten = material("plastik", "dunkelgrau")
    # Keil: vorne 12 mm, hinten 17 mm hoch (Profil in Y/Z, entlang X gezogen)
    prof = [(-0.08, 0.0), (0.08, 0.0), (0.08, 0.014), (0.077, 0.017), (-0.077, 0.012), (-0.08, 0.009)]
    m.sweep([(-0.20, 0.0, 0.0), (0.20, 0.0, 0.0)], prof, koerper, normale=Z_ACHSE)

    def oben(y):
        return 0.012 + 0.005 * (y + 0.077) / 0.154

    U = 0.017
    tasten_liste = []                                       # (x0, y0, x1, y1) der Tastenoberseiten

    def reihe_y(r):
        return -0.060 + U * r + (0.005 if r == 5 else 0.0)

    def taste(x, r, b, h=1):
        y0 = reihe_y(r)
        tasten_liste.append((x + 0.0015, y0 + 0.0015, x + b * U - 0.0015, reihe_y(r + h - 1) + U - 0.0015))

    for start, reihen in ((-0.191, TASTEN_HAUPT), (0.068, TASTEN_NAV)):
        for r, breiten in reihen:
            x = start
            for b in breiten:
                if b > 0:
                    taste(x, r, b)
                x += abs(b) * U
    for r, xu, b, h in TASTEN_ZIFFERN:
        taste(0.123 + xu * U, r, b, h)
    punkte, flaechen = [], []
    for x0, y0, x1, y1 in tasten_liste:
        i = len(punkte)
        za, zb = oben(y0) + 0.004, oben(y1) + 0.004
        punkte += [(x0, y0, za), (x1, y0, za), (x1, y1, zb), (x0, y1, zb), (x0, y0, oben(y0)), (x1, y0, oben(y0))]
        flaechen += [[i, i + 1, i + 2, i + 3], [i + 4, i + 5, i + 1, i]]
    m.netz(punkte, flaechen, tasten)


@modell("pc")
def pc(m):
    gehaeuse = material("metall", "anthrazit")
    front_mat = material("plastik", "schwarz")
    led = material("leuchtend", "#4aa8ff", "led_blau", emit=1.0)
    chrom = material("chrom", "chrom")
    dunkel = material("plastik", "tiefschwarz")
    m.quader((-0.10, -0.205, 0.012), (0.10, 0.22, 0.45), gehaeuse, fase=0.004, ohne="-y")
    m.quader((-0.10, -0.22, 0.012), (0.10, -0.205, 0.45), front_mat, fase=0.006, kanten="-y", ohne="+y")
    for x in (-0.075, 0.075):
        for y in (-0.17, 0.17):
            m.quader((x - 0.015, y - 0.03, 0.0), (x + 0.015, y + 0.03, 0.012), dunkel, ohne="+z")
    # Front: Laufwerksblenden, Ein-Taster mit blauer LED, USB, Lüftungsschlitze
    for z in (0.392, 0.352):
        m.rf("-y", -0.221, (-0.085, 0.085), (z, z + 0.002), dunkel)
    m.zyl((0.0, -0.22, 0.30), (0.0, -0.224, 0.30), 0.012, 12, chrom, deckel=(False, True), glatt=None)
    m.rf("-y", -0.221, (0.024, 0.034), (0.297, 0.303), led)
    for x0 in (-0.022, 0.008):
        m.rf("-y", -0.221, (x0, x0 + 0.014), (0.25, 0.256), dunkel)
    for i in range(6):
        z = 0.06 + 0.016 * i
        m.rf("-y", -0.221, (-0.06, 0.06), (z, z + 0.004), dunkel)
    # Rückseite: Anschlussblende und Netzteil-Lüfter
    m.rf("+y", 0.221, (-0.07, -0.025), (0.22, 0.40), dunkel)
    m.poly([(0.035 + 0.04 * math.cos(math.radians(45 * j)), 0.221, 0.36 + 0.04 * math.sin(math.radians(45 * j)))
            for j in range(8)], dunkel, (0, 1, 0))


@modell("serverschrank")
def serverschrank(m):
    stahl = material("metall", "anthrazit")
    geraet = material("plastik", "schwarz")
    blende = material("metall", "dunkelgrau")
    gruen = material("leuchtend", "#3ddc6a", "led_gruen", emit=1.2)
    orange = material("leuchtend", "#ffb02e", "led_orange", emit=1.0)
    blau = material("leuchtend", "#4aa8ff", "led_blau", emit=1.0)
    # Schrank ohne Fronttür: Seiten, Deckel, Sockel, Rückwand, Querträger oben
    for x0, x1 in ((-0.40, -0.38), (0.38, 0.40)):
        m.quader((x0, -0.425, 0.0), (x1, 0.425, 2.0), stahl, fase=0.004, kanten="-y +y +z")
    m.quader((-0.38, -0.425, 1.97), (0.38, 0.425, 2.0), stahl, fase=0.004, kanten="-y&+z +y&+z", ohne="-x +x")
    m.quader((-0.38, -0.40, 0.0), (0.38, 0.40, 0.10), stahl, ohne="-x +x +z -z")
    m.quader((-0.38, -0.425, 1.90), (0.38, -0.40, 1.97), stahl, ohne="-x +x +z")
    m.rf("+y", 0.425, (-0.38, 0.38), (0.10, 1.97), stahl)
    m.rf("-y", 0.40, (-0.38, 0.38), (0.10, 1.90), geraet)
    m.rf("+z", 0.10, (-0.38, 0.38), (-0.40, 0.40), geraet)
    for x0, x1 in ((-0.265, -0.245), (0.245, 0.265)):
        m.quader((x0, -0.36, 0.10), (x1, -0.34, 1.90), blende, ohne="+z -z +y")
    # Geräte (1 HE = 45 mm), Fronten bei Y −0,36
    he = 0.045
    yf = -0.375

    def platte(z0, n, mat):
        m.quader((-0.241, yf, z0), (0.241, -0.36, z0 + n * he - 0.002), mat, fase=0.003, kanten="-y", ohne="+y")

    def leds(liste, mat, z, b=0.004, h=0.003):
        for x in liste:
            m.rf("-y", yf - 0.001, (x - b / 2, x + b / 2), (z, z + h), mat)

    def server(z, s):
        """2 HE: acht Laufwerksschächte mit LEDs, Status- und Betriebs-LED."""
        platte(z, 2, blende)
        for j in range(8):
            x = -0.20 + 0.045 * j
            m.rf("-y", yf - 0.001, (x, x + 0.038), (z + 0.012, z + 0.074), geraet)
            leds([x + 0.032], gruen if (j + s) % 5 else orange, z + 0.064)
        leds([0.215], blau, z + 0.06)
        leds([0.215], gruen, z + 0.04)

    z = 0.12
    # USV, 3 HE – läuft beim Stromausfall auf Batterie: orange LED, Anzeige
    platte(z, 3, geraet)
    m.rf("-y", yf - 0.001, (-0.06, 0.06), (z + 0.07, z + 0.10), blau)
    leds([0.10, 0.12], gruen, z + 0.085)
    leds([0.14], orange, z + 0.085)
    z += 4 * he                                              # dazu eine HE frei
    for s in range(3):
        server(z, s)
        z += 2 * he
    z += he
    # zwei Switches mit 24 Ports und Port-LEDs, jeweils darunter ein Patchfeld
    for s in range(2):
        for art in ("patch", "switch"):
            platte(z, 1, blende)
            for j in range(24):
                x = -0.20 + 0.0165 * j + (0.012 if j >= 12 else 0.0)
                m.rf("-y", yf - 0.001, (x, x + 0.012), (z + 0.008, z + 0.024), geraet)
                if art == "switch" and (j * 7 + s * 3) % 4:
                    leds([x + 0.006], gruen if (j + s) % 6 else orange, z + 0.03, b=0.004, h=0.004)
            if art == "switch":
                leds([0.215, 0.225], gruen, z + 0.02)
            z += he
    z += he
    for s in range(2):
        server(z, s + 3)
        z += 2 * he
    # Blindplatten (je 4 HE) bis oben, darüber bleibt der Schrank leer
    while z + 4 * he <= 1.90:
        platte(z, 4, geraet)
        z += 4 * he


# ------------------------------------------------------------------------------
# Lehrerzimmer
# ------------------------------------------------------------------------------


@modell("tisch_gross")
def tisch_gross(m):
    holz = material("holz", "eiche")
    alu = material("metall", "alu")
    stahl = material("metall", "anthrazit")
    schwarz = material("plastik", "schwarz")
    m.quader((-1.0, -0.50, 0.73), (1.0, 0.50, 0.76), holz, fase=0.004, kanten="+z")
    # vier Rundbeine, 10 cm von den Enden – Module lassen sich in X aneinanderreihen
    for x in (-0.90, 0.90):
        for y in (-0.42, 0.42):
            m.zyl((x, y, 0.012), (x, y, 0.73), 0.03, 10, alu, deckel=(False, False))
            m.zyl((x, y, 0.0), (x, y, 0.012), 0.032, 10, schwarz, deckel=(False, True))
        m.quader((x - 0.01, -0.39, 0.67), (x + 0.01, 0.39, 0.73), stahl, ohne="+z -y +y")
    for y in (-0.42, 0.42):
        m.quader((-0.87, y - 0.01, 0.67), (0.87, y + 0.01, 0.73), stahl, ohne="+z -x +x")
    # Kabelwanne und Kabeldurchlass in der Mitte
    m.quader((-0.40, -0.10, 0.64), (0.40, 0.10, 0.70), stahl, ohne="+z")
    m.zyl((0.0, 0.0, 0.76), (0.0, 0.0, 0.762), 0.04, 12, schwarz, deckel=(False, True), glatt=None)


@modell("kaffeemaschine")
def kaffeemaschine(m):
    schwarz = material("plastik", "schwarz")
    silber = material("metall", "edelstahl")
    chrom = material("chrom", "chrom")
    dunkel = material("plastik", "tiefschwarz")
    led = material("leuchtend", "#ff2a1f", "led_rot", emit=1.2)
    tasse = material("keramik", "reinweiss")
    # Korpus hinten (runde Kanten), Kopf vorne oben, Seitenwangen um die Ausgabe
    m.loft([ring(-0.165, -0.09, 0.165, 0.21, 0.03, 0.0, einzug=0.003), ring(-0.165, -0.09, 0.165, 0.21, 0.03, 0.004),
            ring(-0.165, -0.09, 0.165, 0.21, 0.03, 0.43), ring(-0.165, -0.09, 0.165, 0.21, 0.03, 0.45, einzug=0.01)],
           schwarz, zu=True, deckel=(True, True), auto=False, glatt=40)
    m.quader((-0.165, -0.19, 0.26), (0.165, -0.09, 0.45), schwarz, fase=0.008, kanten="-y +z", ohne="+y")
    for x0, x1 in ((-0.165, -0.135), (0.135, 0.165)):
        m.quader((x0, -0.19, 0.0), (x1, -0.09, 0.26), schwarz, fase=0.004, kanten="-y", ohne="+y +z")
    # Bedienfeld mit Anzeige, vier Tasten und roter LED
    m.quader((-0.15, -0.195, 0.28), (0.15, -0.19, 0.43), silber, ohne="+y")
    m.rf("-y", -0.196, (-0.06, 0.06), (0.37, 0.41), dunkel)
    for x in (-0.09, -0.03, 0.03, 0.09):
        m.zyl((x, -0.195, 0.32), (x, -0.199, 0.32), 0.011, 8, chrom, deckel=(False, True), glatt=None)
    m.rf("-y", -0.196, (0.115, 0.121), (0.40, 0.406), led)
    # Auslauf, Abtropfschale mit Gitter, Bohnenbehälter-Deckel
    for x in (-0.015, 0.015):
        m.zyl((x, -0.14, 0.26), (x, -0.14, 0.232), 0.008, 8, chrom, deckel=(False, True))
    m.quader((-0.135, -0.20, 0.0), (0.135, -0.09, 0.04), silber, fase=0.004, kanten="+z -y", ohne="+y")
    for i in range(5):
        x = -0.10 + 0.05 * i
        m.rf("+z", 0.041,(x - 0.012, x + 0.012), (-0.185, -0.10), dunkel)
    m.quader((-0.09, 0.03, 0.45), (0.09, 0.17, 0.46), dunkel, fase=0.004, kanten="+z", ohne="-z")
    # Tasse mit Kaffee unter dem Auslauf
    prof = [(0.0, 0.04), (0.027, 0.04), (0.034, 0.047), (0.036, 0.11), (0.033, 0.11), (0.031, 0.10), (0.0, 0.10)]
    m.dreh(prof, 10, tasse, M=T(0.0, -0.14, 0.0), glatt=40, mats=[tasse] * 5 + [dunkel])
    m.rohr([(0.034, -0.14, 0.095), (0.05, -0.14, 0.095), (0.055, -0.14, 0.075), (0.05, -0.14, 0.058),
            (0.035, -0.14, 0.058)], 0.004, 6, tasse)


@modell("theke")
def theke(m):
    platte = material("holz", "eiche")
    korpus = material("lack", "reinweiss")
    griff = material("metall", "alu")
    stahl = material("metall", "edelstahl")
    chrom = material("chrom", "chrom")
    sockel = material("plastik", "dunkelgrau")
    m.quader((-0.998, -0.28, 0.10), (0.998, 0.30, 0.86), korpus, ohne="-y +z -z")
    m.quader((-0.998, -0.24, 0.0), (0.998, 0.28, 0.10), sockel, ohne="+z -z")
    # Geschirrspüler, Spülenschrank, Schubladen, Kühlschrank
    unterschrank_fronten(m, [(-0.998, -0.40, "voll"), (-0.40, 0.20, "tuer2"), (0.20, 0.60, "schub3"),
                             (0.60, 0.998, "tuer_r")], -0.295, 0.10, 0.86, korpus, griff)
    loch = (-0.30, -0.17, 0.10, 0.19)
    platte_mit_ausschnitt(m, (-1.0, -0.30, 0.86), (1.0, 0.30, 0.90), loch, platte)
    becken(m, loch, 0.90, 0.72, stahl)
    lx0, ly0, lx1, ly1 = loch
    for a, b in (((lx0 - 0.025, lx1 + 0.025), (ly0 - 0.025, ly0)), ((lx0 - 0.025, lx1 + 0.025), (ly1, ly1 + 0.025)),
                 ((lx0 - 0.025, lx0), (ly0, ly1)), ((lx1, lx1 + 0.025), (ly0, ly1))):
        m.rf("+z", 0.901, a, b, stahl)
    m.zyl((-0.10, 0.0, 0.72), (-0.10, 0.0, 0.721), 0.025, 10, sockel, deckel=(False, True), glatt=None)
    # Einhebel-Mischer hinter dem Becken
    m.zyl((-0.10, 0.245, 0.90), (-0.10, 0.245, 0.96), 0.022, 10, chrom, deckel=(False, True))
    m.rohr([(-0.10, 0.245, 0.96), (-0.10, 0.245, 1.12), (-0.10, 0.22, 1.16), (-0.10, 0.16, 1.17),
            (-0.10, 0.10, 1.13), (-0.10, 0.09, 1.08)], 0.012, 8, chrom, deckel=(False, True))
    m.stab((-0.10, 0.25, 0.965), (-0.10, 0.30, 0.99), 0.012, 0.016, chrom, normale=X_ACHSE)


@modell("postfaecher")
def postfaecher(m):
    holz = material("holz", "buche")
    papier = material("plastik", "weiss")
    schild = material("schild", "reinweiss")
    # Korpus 2,00 × 0,35 × 0,90 an der Wand, Unterkante Z 1,0; 2 Reihen × 8 Fächer
    for x0, x1 in ((-1.0, -0.98), (0.98, 1.0)):
        m.quader((x0, -0.35, 1.0), (x1, 0.0, 1.90), holz, fase=0.003, kanten="-y", ohne="+y")
    for z0, z1 in ((1.0, 1.02), (1.44, 1.46), (1.88, 1.90)):
        m.quader((-0.98, -0.35, z0), (0.98, -0.005, z1), holz, fase=0.003 if z1 == 1.90 else 0.0,
                 kanten="-y&+z", ohne="+y -x +x")
    m.rf("-y", -0.005, (-0.98, 0.98), (1.02, 1.88), holz)
    mitten = [-0.98 + 0.245 * k for k in range(1, 8)]
    for c in mitten:
        for z0, z1 in ((1.02, 1.44), (1.46, 1.88)):
            m.quader((c - 0.008, -0.35, z0), (c + 0.008, -0.005, z1), holz, ohne="+y -z +z")
    # Namensschilder an den Vorderkanten, Papierstapel in einigen Fächern
    stapel = {(0, 0): 0.03, (0, 2): 0.06, (0, 3): 0.012, (0, 5): 0.04, (0, 7): 0.02,
              (1, 1): 0.025, (1, 4): 0.05, (1, 6): 0.015}
    for reihe, zb in ((0, 1.02), (1, 1.46)):
        for k in range(8):
            x0 = -0.98 + 0.245 * k + (0.008 if k else 0.0)
            x1 = -0.98 + 0.245 * (k + 1) - (0.008 if k < 7 else 0.0)
            c = (x0 + x1) / 2
            m.rf("-y", -0.351, (round(c - 0.05, 3), round(c + 0.05, 3)), (zb - 0.017, zb - 0.003), schild)
            h = stapel.get((reihe, k))
            if h:
                m.quader((x0 + 0.02, -0.32, zb), (x1 - 0.02, -0.02, zb + h), papier, ohne="-z +y")
