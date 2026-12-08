# -*- coding: utf-8 -*-
"""
Stromausfall – Mensa und Bibliothek.
mensa_tisch, mensa_bank, essensausgabe, getraenkeautomat, tablett, buecherregal, lesetisch.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y).
"""
import math

from bau import R, T, becken, kreis, material, modell, rechteck, ring

X_ACHSE = (1, 0, 0)
Y_ACHSE = (0, 1, 0)
Z_ACHSE = (0, 0, 1)


# ------------------------------------------------------------------------------
# Mensa
# ------------------------------------------------------------------------------


@modell("mensa_tisch")
def mensa_tisch(m):
    platte = material("holz", "buche")
    stahl = material("metall", "anthrazit")
    gleiter = material("plastik", "schwarz")
    # Platte 2,40 × 0,80, 25 mm stark, Oberkanten und Ecken gefast
    m.quader((-1.20, -0.40, 0.735), (1.20, 0.40, 0.76), platte, fase=0.004, kanten="+z z")
    # vier Beine aus Vierkantrohr 50 × 50 auf Gleitern, Zarge rundum
    rohr = rechteck(-0.025, -0.025, 0.025, 0.025, 0.006)
    for x in (-1.10, 1.10):
        for y in (-0.32, 0.32):
            m.sweep([(x, y, 0.012), (x, y, 0.735)], rohr, stahl, normale=Y_ACHSE, deckel=(False, False))
            m.quader((x - 0.026, y - 0.026, 0.0), (x + 0.026, y + 0.026, 0.012), gleiter, ohne="-z +z")
    for y0, y1 in ((-0.33, -0.31), (0.31, 0.33)):
        m.quader((-1.075, y0, 0.675), (1.075, y1, 0.735), stahl, ohne="-x +x +z")
    for x0, x1 in ((-1.11, -1.09), (1.09, 1.11)):
        m.quader((x0, -0.295, 0.675), (x1, 0.295, 0.735), stahl, ohne="-y +y +z")


@modell("mensa_bank")
def mensa_bank(m):
    holz = material("holz", "buche")
    stahl = material("metall", "anthrazit")
    gleiter = material("plastik", "schwarz")
    m.quader((-1.15, -0.15, 0.43), (1.15, 0.15, 0.46), holz, fase=0.004, kanten="+z z")
    rohr = rechteck(-0.015, -0.015, 0.015, 0.015, 0.004)
    for x in (-0.95, 0.95):
        # Trapez-Bügel aus Vierkantrohr 30 × 30, Füße waagrecht abgeschnitten, Querstrebe unten
        m.sweep([(x, -0.13, 0.008), (x, -0.10, 0.415), (x, 0.10, 0.415), (x, 0.13, 0.008)], rohr, stahl,
                normale=X_ACHSE, deckel=(False, False), schnitt=(Z_ACHSE, Z_ACHSE))
        for y in (-0.13, 0.13):
            m.quader((x - 0.017, y - 0.017, 0.0), (x + 0.017, y + 0.017, 0.008), gleiter, ohne="-z +z")
        m.quader((x - 0.01, -0.121, 0.11), (x + 0.01, 0.121, 0.13), stahl, ohne="-y +y")
    # Längstraverse zwischen den Querstreben
    m.quader((-0.955, -0.012, 0.112), (0.955, 0.012, 0.128), stahl, ohne="-x +x")


@modell("essensausgabe")
def essensausgabe(m):
    stahl = material("metall", "edelstahl")
    chrom = material("chrom", "chrom")
    glas = material("glas", "#cfe6e4", "spuckschutz", alpha=0.25)
    schwarz = material("plastik", "schwarz")
    kartoffel = material("plastik", "gelb")
    sosse = material("plastik", "orange")
    # Unterbau aus Edelstahl auf schwarzem Sockel; Schüler stehen vorne (−Y), das Personal hinten
    m.quader((-1.0, -0.12, 0.10), (1.0, 0.35, 0.90), stahl, fase=0.004, kanten="z", ohne="+z")
    m.quader((-0.98, -0.10, 0.0), (0.98, 0.33, 0.10), schwarz, ohne="+z -z")
    for x in (-0.333, 0.333):
        m.rf("-y", -0.121, (x - 0.001, x + 0.001), (0.12, 0.88), schwarz)
    m.rf("+y", 0.351, (-0.001, 0.001), (0.12, 0.88), schwarz)
    for x0, x1 in ((-0.08, -0.05), (0.05, 0.08)):
        m.rf("+y", 0.351, (x0, x1), (0.45, 0.60), schwarz)
    # Arbeitsplatte mit drei Wärmebecken (GN 1/1, 53 × 32,5 cm), vorne 2 cm Überstand
    loecher = [(-0.885, -0.355), (-0.265, 0.265), (0.355, 0.885)]
    ly0, ly1 = -0.04, 0.285
    m.quader((-1.0, -0.14, 0.90), (1.0, ly0, 0.92), stahl, fase=0.003, kanten="-y&+z", ohne="+y")
    m.quader((-1.0, ly1, 0.90), (1.0, 0.35, 0.92), stahl, ohne="-y -z")
    for xa, xb, ohne in ((-1.0, -0.885, "-y +y +x -z"), (-0.355, -0.265, "-y +y -x +x -z"),
                         (0.265, 0.355, "-y +y -x +x -z"), (0.885, 1.0, "-y +y -x -z")):
        m.quader((xa, ly0, 0.90), (xb, ly1, 0.92), stahl, ohne=ohne)
    for xa, xb in loecher:
        becken(m, (xa, ly0, xb, ly1), 0.92, 0.76, stahl)
    # links Kartoffeln, in der Mitte Soße mit Schöpfkelle, rechts schon leer
    xa, xb = loecher[0]
    m.rf("+z", 0.845, (xa, xb), (ly0, ly1), kartoffel)
    for i, (px, py) in enumerate(((-0.80, 0.02), (-0.72, 0.06), (-0.64, 0.01), (-0.50, 0.05), (-0.43, 0.20),
                                  (-0.78, 0.19), (-0.61, 0.16))):
        m.kugel((px, py, 0.848), 0.03 - 0.002 * (i % 3), 8, 3, kartoffel, rz=0.022)
    xa, xb = loecher[1]
    m.rf("+z", 0.87, (xa, xb), (ly0, ly1), sosse)
    m.kugel((0.05, 0.10, 0.872), 0.04, 8, 3, chrom, rz=0.018)
    m.rohr([(0.05, 0.13, 0.875), (0.05, 0.20, 0.94), (0.05, 0.26, 0.99)], 0.006, 8, chrom, deckel=(False, True))
    # Tablettrutsche: drei Rundrohre auf drei Konsolen mit Schrägstrebe
    for y in (-0.335, -0.275, -0.215):
        m.rohr([(-1.0, y, 0.85), (1.0, y, 0.85)], 0.012, 8, chrom, deckel=(True, True))
    for x in (-0.85, 0.0, 0.85):
        m.quader((x - 0.015, -0.35, 0.826), (x + 0.015, -0.12, 0.838), stahl, ohne="+y")
        m.stab((x, -0.12, 0.70), (x, -0.26, 0.826), 0.006, 0.03, stahl, normale=X_ACHSE)
    # Spuckschutz: Glasscheibe zwischen zwei schrägen Pfosten, oben ein Querrohr, vier Klemmen

    def y_bei(z):
        return -0.10 + (z - 0.92) / 6.0

    for x in (-0.96, 0.96):
        m.rohr([(x, -0.10, 0.92), (x, -0.02, 1.40)], 0.012, 8, chrom, deckel=(False, True))
    m.rohr([(-0.972, -0.02, 1.40), (0.972, -0.02, 1.40)], 0.01, 8, chrom, deckel=(True, True))
    za, zb = 1.10, 1.38
    m.flaeche([(-0.946, y_bei(za), za), (0.946, y_bei(za), za), (0.946, y_bei(zb), zb), (-0.946, y_bei(zb), zb)],
              glas, beidseitig=True)
    for x in (-0.96, 0.96):
        for z in (1.12, 1.36):
            yc = round(y_bei(z), 3)
            m.quader((x - 0.016, yc - 0.01, z - 0.015), (x + 0.016, yc + 0.01, z + 0.015), chrom)


@modell("getraenkeautomat")
def getraenkeautomat(m):
    lack = material("lack", "rot")
    licht = material("leuchtend", "#f2f6ff", "automat", emit=1.1)
    alu = material("metall", "alu")
    blau = material("plastik", "blau")
    orange = material("plastik", "orange")
    schwarz = material("plastik", "schwarz")
    # Gehäuse (vorne offen, davor liegt die Tür), schwarzer Sockel
    m.quader((-0.45, -0.38, 0.04), (0.45, 0.40, 1.85), lack, fase=0.008, ohne="-y")
    m.quader((-0.43, -0.37, 0.0), (0.43, 0.38, 0.04), schwarz, ohne="+z -z")
    # Tür: Sichtfenster links (beleuchtete Nische), Bedienfeld rechts
    fx0, fx1, fz0, fz1 = -0.40, 0.15, 0.70, 1.75
    yv, yh, yb = -0.40, -0.38, -0.20
    k = 0.006
    m.quader((-0.45, yv, 0.04), (fx0, yh, 1.85), lack, fase=k, kanten="-y", ohne="+y")
    m.quader((fx1, yv, 0.04), (0.45, yh, 1.85), lack, fase=k, kanten="-y", ohne="+y")
    m.quader((fx0, yv, fz1), (fx1, yh, 1.85), lack, fase=k, kanten="-y", ohne="+y -x +x")
    m.quader((fx0, yv, 0.04), (fx1, yh, fz0), lack, fase=k, kanten="-y", ohne="+y -x +x")
    # Nische: Rückwand, Seiten und Decke leuchten, Boden und Fachböden aus Alu
    m.rf("-y", yb, (fx0, fx1), (fz0, fz1), licht)
    m.rf("+x", fx0, (yh, yb), (fz0, fz1), licht)
    m.rf("-x", fx1, (yh, yb), (fz0, fz1), licht)
    m.rf("-z", fz1, (fx0, fx1), (yh, yb), licht)
    m.rf("+z", fz0, (fx0, fx1), (yh, yb), alu)
    for z in (0.97, 1.23, 1.49):
        m.quader((fx0, yh, z - 0.01), (fx1, yb, z), alu, ohne="-x +x +y")
    # unten eine Reihe Dosen, darüber drei Reihen Flaschen (Deckel aus Alu)
    for i in range(5):
        x = -0.315 + 0.095 * i
        mat = blau if i % 2 else orange
        m.zyl((x, -0.29, fz0), (x, -0.29, fz0 + 0.115), 0.033, 8, mat, deckel=(False, True), mats=[mat, mat, alu])
    flasche = [(0.031, 0.0), (0.031, 0.15), (0.014, 0.19), (0.014, 0.215), (0.0, 0.215)]
    for z, mat in ((0.97, blau), (1.23, orange), (1.49, blau)):
        for i in range(4):
            m.dreh(flasche, 8, mat, M=T(-0.305 + 0.12 * i, -0.29, z), glatt=50, mats=[mat, mat, alu, alu])
    # Bedienfeld: Leuchtanzeige, 3 × 4 Wahltasten, Münzeinwurf, Geldrückgabe
    yf = yv - 0.001
    m.rf("-y", yf, (0.21, 0.39), (1.52, 1.60), licht)
    for r_ in range(4):
        for c in range(3):
            x, z = 0.22 + 0.06 * c, 1.40 - 0.05 * r_
            m.rf("-y", yf, (x, x + 0.04), (z, z + 0.03), schwarz)
    m.quader((0.25, -0.41, 1.00), (0.35, yv, 1.12), alu, fase=0.003, kanten="-y", ohne="+y")
    m.rf("-y", -0.411, (0.296, 0.304), (1.03, 1.09), schwarz)
    m.rf("-y", yf, (0.25, 0.35), (0.56, 0.64), schwarz)
    # Leuchtband oben und Ausgabefach unten (schwarze Klappe mit Griffleiste)
    m.rf("-y", yf, (-0.40, 0.40), (1.77, 1.83), licht)
    m.rf("-y", yf, (-0.36, 0.11), (0.15, 0.35), schwarz)
    m.quader((-0.20, -0.415, 0.30), (-0.05, yv, 0.315), alu, ohne="+y")


@modell("tablett")
def tablett(m):
    kunststoff = material("plastik", "#6b4f3a", "tablett")

    def r(z, e):
        return ring(-0.20, -0.14, 0.20, 0.14, 0.035, z, seg=3, einzug=e)

    # Boden, schräge Außenwand, runder Rand, Innenwand, Innenboden
    m.loft([r(0.0, 0.006), r(0.014, 0.0), r(0.02, 0.003), r(0.02, 0.008), r(0.006, 0.016)],
           kunststoff, zu=True, deckel=(True, True), glatt=40)


# ------------------------------------------------------------------------------
# Bibliothek
# ------------------------------------------------------------------------------

BOEDEN = (0.08, 0.50, 0.92, 1.34)
BUCH_H = 0.32


@modell("buecherregal")
def buecherregal(m):
    holz = material("holz", "ahorn")
    buch = material("buecher", "#6f5a4a", "regal")
    seiten = material("plastik", "cremeweiss")
    rot = material("plastik", "rot")
    blau = material("plastik", "dunkelblau")
    schild = material("schild", "reinweiss")
    # Korpus: zwei Seiten, Deckplatte, Kopfblenden mit Schild auf beiden Seiten, Sockel, Mittelwand
    for x0, x1 in ((-0.50, -0.48), (0.48, 0.50)):
        m.quader((x0, -0.22, 0.0), (x1, 0.22, 1.925), holz, fase=0.003, kanten="z", ohne="-z +z")
    m.quader((-0.50, -0.22, 1.925), (0.50, 0.22, 1.95), holz, fase=0.004, kanten="+z")
    for y0, y1, seite, ys in ((-0.22, -0.20, "-y", -0.221), (0.20, 0.22, "+y", 0.221)):
        m.quader((-0.48, y0, 1.835), (0.48, y1, 1.925), holz, ohne="-x +x +z")
        m.rf(seite, ys, (-0.20, 0.20), (1.855, 1.905), schild)
    m.quader((-0.48, -0.20, 0.0), (0.48, 0.20, 0.055), holz, ohne="-x +x -z +z")
    m.quader((-0.48, -0.006, 0.08), (0.48, 0.006, 1.925), holz, ohne="-x +x -z +z")
    for s in BOEDEN:
        m.quader((-0.48, -0.22, s - 0.025), (0.48, 0.22, s), holz, ohne="-x +x")

    # Bücher: pro Boden und Seite eine Fläche "buecher" (0,32 hoch), oben Seitenschnitt, offene Enden in Blau
    def reihe(s, sg, xa, xb):
        yf, yi = sg * 0.20, sg * 0.006
        tiefe = tuple(sorted((yf, yi)))
        m.rf("+y" if sg > 0 else "-y", yf, (xa, xb), (s, s + BUCH_H), buch)
        m.rf("+z", s + BUCH_H, (xa, xb), tiefe, seiten)
        if xa > -0.48:
            m.rf("-x", xa, tiefe, (s, s + BUCH_H), blau)
        if xb < 0.48:
            m.rf("+x", xb, tiefe, (s, s + BUCH_H), blau)

    for s in BOEDEN[:3]:
        reihe(s, -1, -0.48, 0.48)
        reihe(s, 1, -0.48, 0.48)
    reihe(BOEDEN[3], -1, -0.48, 0.26)
    reihe(BOEDEN[3], 1, -0.20, 0.48)
    # vorne oben: drei schräg an die Seitenwand gelehnte Bücher
    th = math.radians(16)
    xp = 0.404
    for t, h, mat in ((0.032, 0.27, rot), (0.028, 0.30, seiten), (0.036, 0.25, blau)):
        m.quader((-t, -0.085, 0.0), (0.0, 0.085, h), mat, ohne="-z", M=T(xp, -0.10, BOEDEN[3]) @ R(16, "Y"))
        xp -= t / math.cos(th)
    # hinten oben: ein kleiner Stapel liegender Bücher
    z = BOEDEN[3]
    for w, d, t, cx, cy, a, mat in ((0.24, 0.17, 0.035, -0.335, 0.105, 0, blau),
                                    (0.22, 0.155, 0.03, -0.33, 0.11, 5, rot),
                                    (0.20, 0.14, 0.025, -0.34, 0.10, -4, seiten)):
        m.quader((-w / 2, -d / 2, 0.0), (w / 2, d / 2, t), mat, ohne="-z", M=T(cx, cy, z) @ R(a, "Z"))
        z += t


@modell("lesetisch")
def lesetisch(m):
    holz = material("holz", "eiche")
    alu = material("metall", "alu")
    schwarz = material("plastik", "schwarz")
    # Platte 1,80 × 0,80, Beine 6 × 6 cm, Zarge 10 cm hoch, 5 mm hinter den Beinen
    m.quader((-0.90, -0.40, 0.73), (0.90, 0.40, 0.76), holz, fase=0.004, kanten="+z z")
    for x in (-0.82, 0.82):
        for y in (-0.32, 0.32):
            m.quader((x - 0.03, y - 0.03, 0.0), (x + 0.03, y + 0.03, 0.73), holz, fase=0.004, kanten="z", ohne="+z")
    for y0, y1 in ((-0.345, -0.325), (0.325, 0.345)):
        m.quader((-0.79, y0, 0.63), (0.79, y1, 0.73), holz, ohne="-x +x +z")
    for x0, x1 in ((-0.845, -0.825), (0.825, 0.845)):
        m.quader((x0, -0.29, 0.63), (x1, 0.29, 0.73), holz, ohne="-y +y +z")
    # Steckdosen-Einsatz in der Tischmitte (Alu-Deckel, zwei Dosen)
    m.quader((-0.09, -0.045, 0.76), (0.09, 0.045, 0.763), alu, fase=0.002, kanten="+z", ohne="-z")
    for x in (-0.04, 0.04):
        m.poly([(x + px, py, 0.764) for px, py in kreis(0.019, 8)], schwarz, Z_ACHSE)
