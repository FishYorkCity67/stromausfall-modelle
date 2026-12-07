# -*- coding: utf-8 -*-
"""
Stromausfall – die verlorenen Sachen zum Einsammeln und die Batterie.
Sie liegen auf dem Boden oder auf Tischen: Ursprung unten in der Mitte, liegend, viele kleine Details.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y). Kleine Details liegen im ganzen Millimeter-Raster,
weil der Export auf mm rundet.
"""
import math

from mathutils import Vector

from bau import R, S, T, material, modell, rechteck, richtung, rund_rechteck

Y_ACHSE = (0, 1, 0)
Z_ACHSE = (0, 0, 1)


def ring(x0, y0, x1, y1, r, z, seg=3, einzug=0.0):
    """Abgerundetes Rechteck als 3D-Ring auf Höhe z (gegen den Uhrzeigersinn von oben), optional eingezogen."""
    e = einzug
    return [(x, y, z) for x, y in rund_rechteck(x0 + e, y0 + e, x1 - e, y1 - e, max(r - e, 0.0005), seg)]


def flach_radius(r, seg):
    """Eckradius eines seg-Ecks, dessen Seitenflächen den Abstand r von der Achse haben."""
    return r / math.cos(math.pi / seg)


# ------------------------------------------------------------------------------
# Fußball: abgestumpftes Ikosaeder, jede Fläche in Vierecke geteilt und auf die Kugel gelegt
# ------------------------------------------------------------------------------


def _ikosaeder():
    p = (1 + 5 ** 0.5) / 2
    v = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p),
         (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
         (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
         (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [Vector(x).normalized() for x in v]
    for i, (a, b, c) in enumerate(f):                       # alle Dreiecke nach außen drehen
        if (v[b] - v[a]).cross(v[c] - v[a]).dot(v[a] + v[b] + v[c]) < 0:
            f[i] = (a, c, b)
    return v, f


@modell("ball")
def ball(m):
    weiss = material("plastik", "reinweiss")
    schwarz = material("plastik", "schwarz")
    r = 0.11
    iv, ifl = _ikosaeder()
    dreh = iv[0].rotation_difference(Vector((0, 0, -1)))   # eine Fünfeck-Mitte zeigt nach unten
    iv = [dreh @ x for x in iv]
    punkte, nummer = [], {}

    def ecke(schluessel, richtung):
        if schluessel not in nummer:
            nummer[schluessel] = len(punkte)
            d = richtung.normalized()
            punkte.append((d.x * r, d.y * r, r + d.z * r))
        return nummer[schluessel]

    def kante_pkt(i, j):                                    # Punkt auf der Kante i–j, nahe bei i
        return ecke(("k", i, j), iv[i] * 2 / 3 + iv[j] / 3)

    vielecke = []                                           # (Eckpunkte gegen den Uhrzeigersinn, Material)
    for i in range(12):                                     # Fünfecke um jede Ikosaeder-Ecke
        weiter = {}
        for f in ifl:
            if i in f:
                k = f.index(i)
                weiter[f[(k + 1) % 3]] = f[(k + 2) % 3]
        start = next(iter(weiter))
        folge = [start]
        while len(folge) < 5:
            folge.append(weiter[folge[-1]])
        vielecke.append(([kante_pkt(i, n) for n in folge], schwarz))
    for a, b, c in ifl:                                     # Sechsecke auf jeder Ikosaeder-Fläche
        vielecke.append(([kante_pkt(a, b), kante_pkt(b, a), kante_pkt(b, c), kante_pkt(c, b),
                          kante_pkt(c, a), kante_pkt(a, c)], weiss))
    flaechen, mats = [], []
    for nr, (ecken, mat) in enumerate(vielecke):
        mitte = sum((Vector(punkte[e]) - Vector((0, 0, r)) for e in ecken), Vector())
        z = ecke(("m", nr), mitte)
        n = len(ecken)
        for k in range(n):
            a, b, c = ecken[k - 1], ecken[k], ecken[(k + 1) % n]
            e_vor = ecke(("e", min(a, b), max(a, b)), Vector(punkte[a]) + Vector(punkte[b]) - Vector((0, 0, 2 * r)))
            e_nach = ecke(("e", min(b, c), max(b, c)), Vector(punkte[b]) + Vector(punkte[c]) - Vector((0, 0, 2 * r)))
            flaechen.append((b, e_nach, z, e_vor))
            mats.append(mat)
    m.netz(punkte, flaechen, mats, glatt=60)


# ------------------------------------------------------------------------------
# Batterie Typ D, liegend entlang X, ruht auf einer Fläche (rollt nicht weg)
# ------------------------------------------------------------------------------


@modell("batterie")
def batterie(m):
    schwarz = material("lack", "schwarz")
    gruen = material("lack", "gruen")
    blech = material("metall", "edelstahl")
    pol = material("chrom", "chrom")
    seg = 12
    k = flach_radius(1.0, seg)
    # (Radius bis zur Seitenfläche, Länge ab Minuspol); Minuspol-Scheibe etwas versenkt
    prof = [(0.0, 0.002), (0.016, 0.002), (0.019, 0.0), (0.0225, 0.003), (0.0225, 0.060), (0.0225, 0.093),
            (0.020, 0.096), (0.017, 0.095), (0.009, 0.095), (0.009, 0.099), (0.007, 0.100), (0.0, 0.100)]
    mats = [blech, schwarz, schwarz, schwarz, gruen, gruen, gruen, blech, pol, pol, pol]
    M = T(-0.05, 0.0, 0.0225) @ R(90, "Y")                  # lokale Z-Achse → +X, eine Fläche liegt unten
    m.dreh([(r * k, z) for r, z in prof], seg, schwarz, M=M, glatt=40, mats=mats)


# ------------------------------------------------------------------------------
# Handy mit Hülle, Bildschirm oben, Oberseite des Handys bei +Y
# ------------------------------------------------------------------------------


@modell("handy")
def handy(m):
    huelle = material("plastik", "lila")
    front = material("plastik", "tiefschwarz")
    bild = material("leuchtend", "hellblau", "handy_bildschirm", emit=1.6)
    b, l, rc = 0.040, 0.080, 0.010
    ringe = [
        ring(-b, -l, b, l, rc, 0.000, einzug=0.001),        # Unterkante, leicht eingezogen
        ring(-b, -l, b, l, rc, 0.001),
        ring(-b, -l, b, l, rc, 0.011),
        ring(-b, -l, b, l, rc, 0.012, einzug=0.001),        # Oberkante der Hülle
        ring(-b, -l, b, l, rc, 0.012, einzug=0.003),        # Rand der Hülle steht 1 mm über dem Glas
        ring(-b, -l, b, l, rc, 0.011, einzug=0.003),
        [(x, y, 0.011) for x, y in rund_rechteck(-b + 0.005, -l + 0.009, b - 0.005, l - 0.009, 0.005, 3)],
    ]
    m.loft(ringe, huelle, zu=True, deckel=(True, False), glatt=50, auto=False,
           mats=[huelle, huelle, huelle, huelle, huelle, front])
    m.flaeche(ringe[-1], bild)                              # Bildschirm
    # Tasten unter der Hülle: rechts Ein/Aus, links Lautstärke
    m.quader((b, 0.030, 0.004), (b + 0.001, 0.045, 0.008), huelle, ohne="-x")
    m.quader((-b - 0.001, 0.015, 0.004), (-b, 0.050, 0.008), huelle, ohne="+x")


# ------------------------------------------------------------------------------
# Trinkflasche, stehend, mit Schraubdeckel und Trageschlaufe
# ------------------------------------------------------------------------------


@modell("trinkflasche")
def trinkflasche(m):
    blau = material("lack", "blau")
    weiss = material("lack", "reinweiss")
    deckel = material("plastik", "schwarz")
    prof = [(0.0, 0.003), (0.027, 0.0), (0.033, 0.002), (0.035, 0.008), (0.035, 0.060), (0.035, 0.080),
            (0.035, 0.160), (0.031, 0.180), (0.022, 0.192), (0.022, 0.195), (0.024, 0.195), (0.024, 0.218),
            (0.021, 0.222), (0.0, 0.222)]
    mats = [blau, blau, blau, blau, weiss, blau, blau, blau, blau, deckel, deckel, deckel, deckel]
    m.dreh(prof, 12, blau, glatt=40, mats=mats)
    m.rohr([(-0.011, 0.0, 0.220), (-0.010, 0.0, 0.228), (-0.005, 0.0, 0.233), (0.005, 0.0, 0.233),
            (0.010, 0.0, 0.228), (0.011, 0.0, 0.220)], 0.002, 6, deckel, normale=Y_ACHSE)


# ------------------------------------------------------------------------------
# Schlüsselbund: Ring, zwei Hausschlüssel, ein Briefkastenschlüssel, roter Anhänger mit Schild
# Schlüssel liegen flach, Loch am Ring; die oberen liegen mit dem Kopf auf den unteren.
# ------------------------------------------------------------------------------

def flachteil(m, polys, umriss, z0, z1, mat, M=None):
    """Flaches Teil aus konvexen Teilflächen (2D in mm, gegen den Uhrzeigersinn) mit gemeinsamem Umriss.
    Konvexe Teilflächen statt eines großen Vielecks: keine Splitter-Dreiecke, die beim Runden umklappen."""
    punkte, nr = [], {}

    def ecke(p, z):
        if (p, z) not in nr:
            nr[(p, z)] = len(punkte)
            punkte.append((p[0] / 1000.0, p[1] / 1000.0, z))
        return nr[(p, z)]

    flaechen = []
    for poly in polys:
        flaechen.append([ecke(p, z1) for p in poly])
        flaechen.append([ecke(p, z0) for p in reversed(poly)])
    for k in range(len(umriss)):
        a, b = umriss[k], umriss[(k + 1) % len(umriss)]
        flaechen.append([ecke(a, z0), ecke(b, z0), ecke(b, z1), ecke(a, z1)])
    m.netz(punkte, flaechen, mat, M=M)


def schluessel_form(kopf_unten, kopf_oben, schaft, y_unten, spitze):
    """Teilflächen und Umriss eines Schlüssels (mm): Kopf, Schulter, Bart als Streifen, Spitze.
    schaft: Oberkante mit Zähnen von der Schulter bis zur Spitze; die Unterkante ist gerade (y_unten)."""
    unten = [(x, y_unten) for x, _ in schaft]
    polys = [kopf_unten + kopf_oben, [kopf_unten[-1], unten[0], schaft[0], kopf_oben[0]]]
    for i in range(len(schaft) - 1):
        polys.append([unten[i], unten[i + 1], schaft[i + 1], schaft[i]])
    polys.append([unten[-1]] + spitze + [schaft[-1]])
    return polys, kopf_unten + unten + spitze + list(reversed(schaft)) + kopf_oben


HAUS1 = schluessel_form([(-4, -6), (2, -12), (14, -12), (18, -5)], [(18, 5), (14, 12), (2, 12), (-4, 6)],
                        [(21, 4), (39, 4), (42, 1), (45, 4), (50, 4), (53, 1), (56, 4)], -4,
                        [(58, -4), (61, -1), (61, 3)])
HAUS2 = schluessel_form([(-4, -7), (3, -12), (13, -12), (17, -6)], [(17, 6), (13, 12), (3, 12), (-4, 7)],
                        [(21, 4), (33, 4), (36, 1), (39, 4), (45, 4), (48, 2), (51, 4)], -4,
                        [(55, -4), (58, -1), (58, 3)])
KLEIN = schluessel_form([(-3, -6), (3, -9), (11, -6)], [(11, 6), (3, 9), (-3, 6)],
                        [(13, 3), (24, 3), (27, 0), (30, 3)], -3, [(33, -3), (35, 0), (33, 3)])


@modell("schluessel")
def schluessel(m):
    ring_mat = material("chrom", "chrom")
    messing = material("metall", "messing")
    stahl = material("metall", "edelstahl")
    rot = material("plastik", "rot")
    schild = material("schild", "reinweiss")
    rr = 0.015                                              # Mittellinie des Rings
    pfad = [(rr * math.cos(2 * math.pi * k / 8), rr * math.sin(2 * math.pi * k / 8), 0.0) for k in range(8)]
    m.sweep(pfad, rechteck(-0.001, 0.0, 0.001, 0.005), ring_mat, normale=Z_ACHSE, zu=True, glatt=50)

    def lage(winkel, hub=0.0, laenge=1.0):
        w = math.radians(winkel)
        M = T(rr * math.cos(w), rr * math.sin(w), hub) @ R(winkel, "Z")
        if hub:                                             # Kopf liegt höher, Spitze auf dem Boden
            M = M @ R(math.degrees(math.asin(hub / laenge)), "Y")
        return M

    flachteil(m, *HAUS1, 0.0, 0.002, messing, M=lage(-35))
    flachteil(m, *HAUS2, 0.0, 0.002, stahl, M=lage(5, 0.002, 0.058))
    flachteil(m, *KLEIN, 0.0, 0.002, messing, M=lage(45, 0.004, 0.035))
    # Anhänger: Loch am Ring, zeigt nach außen; die Schildfläche liegt bündig im roten Rahmen
    M = T(rr * math.cos(math.radians(190)), rr * math.sin(math.radians(190)), 0.0) @ R(10, "Z")
    aussen = rund_rechteck(-0.085, -0.012, 0.007, 0.012, 0.006, 2)
    innen = rund_rechteck(-0.080, -0.009, -0.016, 0.009, 0.003, 2)
    a0 = [(x, y, 0.0) for x, y in aussen]
    a1 = [(x, y, 0.002) for x, y in aussen]
    i1 = [(x, y, 0.002) for x, y in innen]
    m.loft([a0, a1], rot, zu=True, deckel=(True, False), auto=False, M=M)
    m.loft([a1, i1], rot, zu=True, auto=False, M=M)
    m.flaeche(i1, schild, M=M)


# ------------------------------------------------------------------------------
# Federmäppchen: blaues Schlampermäppchen, Reißverschluss vorne halb offen, ein Bleistift schaut raus
# ------------------------------------------------------------------------------

# Querschnitt (y, z) in Einheiten halbe Breite / Höhe; flacher Boden, oben flach für den Reißverschluss
MAEPPCHEN = [(0.75, 0.0), (0.97, 0.12), (1.0, 0.40), (0.92, 0.70), (0.70, 0.92), (0.30, 1.0),
             (-0.30, 1.0), (-0.70, 0.92), (-0.92, 0.70), (-1.0, 0.40), (-0.97, 0.12), (-0.75, 0.0)]


@modell("federmaeppchen")
def federmaeppchen(m):
    stoff = material("stoff", "blau")
    zahn = material("metall", "alu")
    futter = material("stoff", "schwarz")
    lack = material("lack", "gelb")
    holz = material("holz", "ahorn")
    mine = material("plastik", "dunkelgrau")
    H, B = 0.07, 0.04
    stationen = [(-0.110, 0.30, 0.80), (-0.100, 0.80, 0.95), (-0.080, 1.0, 1.0),
                 (0.080, 1.0, 1.0), (0.100, 0.80, 0.95), (0.110, 0.30, 0.80)]
    m.loft([[(x, B * sy * ty, H * sz * tz) for ty, tz in MAEPPCHEN] for x, sy, sz in stationen],
           stoff, zu=True, deckel=(True, True), glatt=50)

    def oben(x):                                            # Höhe der flachen Oberseite bei x
        a = abs(x)
        return H if a <= 0.08 else H - 0.05 * H * (a - 0.08) / 0.02

    # geschlossener Teil: Stoffband mit Zahnreihe oben (unten offen, liegt auf dem Stoff)
    band = [(0.0, -0.005), (-0.002, -0.005), (-0.002, 0.005), (0.0, 0.005)]
    m.sweep([(-0.095, 0.0, oben(-0.095)), (-0.080, 0.0, H), (0.035, 0.0, H)], band, stoff,
            normale=Y_ACHSE, mats=[stoff, zahn, stoff], offen=True)
    m.quader((0.033, -0.006, H + 0.002), (0.043, 0.006, H + 0.005), zahn, ohne="-z")          # Schieber
    m.quader((0.043, -0.003, H + 0.002), (0.058, 0.003, H + 0.004), zahn, ohne="-z")          # Zuglasche
    # offener Teil: beide Hälften laufen auseinander, dazwischen das dunkle Innere
    halb = [(0.0, -0.002), (-0.002, -0.002), (-0.002, 0.002), (0.0, 0.002)]
    for s in (-1, 1):
        m.sweep([(0.043, s * 0.002, H), (0.080, s * 0.007, H), (0.088, s * 0.008, oben(0.088))], halb, stoff,
                normale=Y_ACHSE, mats=[stoff, zahn, stoff], offen=True)
    m.poly([(0.043, 0.0, H + 0.001), (0.080, -0.005, H + 0.001), (0.088, -0.006, oben(0.088) + 0.001),
            (0.088, 0.006, oben(0.088) + 0.001), (0.080, 0.005, H + 0.001)], futter, Z_ACHSE)
    # Bleistift: kommt aus der Öffnung, angespitzt
    d = Vector((math.cos(math.radians(12)), 0.0, math.sin(math.radians(12))))
    aus = Vector((0.065, 0.0, H))
    M, L = richtung(aus - d * 0.040, aus + d * 0.067)
    m.dreh([(0.0, 0.0), (0.0035, 0.0), (0.0035, L - 0.012), (0.0012, L - 0.003), (0.0, L)], 6, lack, M=M,
           glatt=None, mats=[lack, lack, holz, mine])


# ------------------------------------------------------------------------------
# Turnbeutel: flach liegend, Öffnung mit Kordelzug bei +Y, weiße Kordeln zu den unteren Ecken
# ------------------------------------------------------------------------------

# Querschnitt (x, z) in Einheiten halbe Breite / Höhe: flacher Boden, Naht an den Seiten
BEUTEL = [(-0.75, 0.0), (0.0, 0.0), (0.75, 0.0), (1.0, 0.08), (0.8, 0.55), (0.45, 0.9), (0.0, 1.0),
          (-0.45, 0.9), (-0.8, 0.55), (-1.0, 0.08)]


@modell("turnbeutel")
def turnbeutel(m):
    stoff = material("stoff", "rot")
    kordel = material("stoff", "reinweiss")
    ecke = material("plastik", "schwarz")
    h = 0.05
    stationen = [(-0.210, 0.165, 0.15), (-0.195, 0.170, 0.55), (-0.100, 0.170, 0.95), (0.020, 0.168, 1.0),
                 (0.120, 0.160, 0.85), (0.170, 0.140, 0.55), (0.192, 0.130, 0.45), (0.210, 0.120, 0.20)]
    m.loft([[(w * tx, y, h * s * tz) for tx, tz in BEUTEL] for y, w, s in stationen],
           stoff, zu=True, deckel=(True, True), glatt=70)

    def seite():
        m.rohr([(0.100, 0.205, 0.008), (0.135, 0.213, 0.0045), (0.163, 0.195, 0.0032), (0.175, 0.140, 0.0032),
                (0.176, 0.000, 0.0032), (0.175, -0.140, 0.0032), (0.169, -0.193, 0.0032), (0.152, -0.207, 0.004)],
               0.003, 6, kordel, glatt=60)
        m.quader((0.138, -0.215, 0.0), (0.168, -0.190, 0.009), ecke, ohne="-z")       # Eckverstärkung
    m.beidseitig_x(seite)


# ------------------------------------------------------------------------------
# Taschenrechner: liegend, Display oben (+Y), 30 Tasten
# ------------------------------------------------------------------------------


@modell("taschenrechner")
def taschenrechner(m):
    gehaeuse = material("plastik", "anthrazit")
    rahmen = material("plastik", "tiefschwarz")
    lcd = material("leuchtend", "lcd", "rechner_display", emit=0.3)
    hell = material("plastik", "hellgrau")
    dunkel = material("plastik", "mittelgrau")
    an = material("plastik", "orange")
    b, l, zo = 0.045, 0.080, 0.017
    m.loft([ring(-b, -l, b, l, 0.006, 0.0, seg=1, einzug=0.001), ring(-b, -l, b, l, 0.006, 0.001, seg=1),
            ring(-b, -l, b, l, 0.006, 0.015, seg=1), ring(-b, -l, b, l, 0.006, zo, seg=1, einzug=0.002)],
           gehaeuse, zu=True, deckel=(True, True), auto=False)
    # Display in einem schwarzen Rahmen, 1 mm erhöht; darüber ein Solarstreifen
    aussen = [(-0.038, 0.033), (0.038, 0.033), (0.038, 0.071), (-0.038, 0.071)]
    innen = [(-0.033, 0.039), (0.033, 0.039), (0.033, 0.065), (-0.033, 0.065)]
    m.loft([[(x, y, zo) for x, y in aussen], [(x, y, zo + 0.001) for x, y in aussen]], rahmen, zu=True, auto=False)
    m.loft([[(x, y, zo + 0.001) for x, y in aussen], [(x, y, zo + 0.001) for x, y in innen]], rahmen,
           zu=True, auto=False)
    m.flaeche([(x, y, zo + 0.001) for x, y in innen], lcd)
    m.quader((-0.022, 0.020, zo), (0.022, 0.027, zo + 0.001), rahmen, ohne="-z")
    # Tasten: Ziffern hell, Rechenzeichen und Funktionen dunkel, AC orange
    for zeile in range(6):
        for spalte in range(5):
            cx, cy = -0.032 + 0.016 * spalte, -0.066 + 0.015 * zeile
            if zeile == 5 and spalte == 4:
                mat = an
            elif zeile >= 4 or spalte >= 3:
                mat = dunkel
            else:
                mat = hell
            m.quader((cx - 0.006, cy - 0.005, zo), (cx + 0.006, cy + 0.005, zo + 0.003), mat, ohne="-z")


# ------------------------------------------------------------------------------
# Brille: steht auf den Fassungen, Bügel eingeklappt
# ------------------------------------------------------------------------------

# Mittellinie der rechten Fassung (x, z), von vorne gesehen gegen den Uhrzeigersinn
LINSE = [(0.013, 0.006), (0.024, 0.002), (0.041, 0.002), (0.054, 0.007), (0.060, 0.019),
         (0.059, 0.032), (0.055, 0.040), (0.036, 0.042), (0.016, 0.040), (0.009, 0.030)]


@modell("brille")
def brille(m):
    rahmen = material("plastik", "schwarz")
    glas = material("lack", "brillenglas")                 # kein „glas“: darauf zeichnet das Spiel Himmel
    scharnier = material("chrom", "chrom")
    yv = -0.0175                                            # Mitte der Fassung (Tiefe −0,020 … −0,015)

    def seite():
        pfad = [(x, yv, z) for x, z in LINSE]
        m.sweep(pfad, rechteck(-0.002, -0.0025, 0.002, 0.0025), rahmen, normale=Y_ACHSE, zu=True, glatt=50)
        m.flaeche(pfad, glas, beidseitig=True)
        m.quader((0.057, -0.020, 0.030), (0.064, -0.010, 0.038), rahmen, ohne="-x")       # Backe
        m.quader((0.059, -0.010, 0.031), (0.063, -0.006, 0.037), scharnier, ohne="-y")    # Scharnier
    m.beidseitig_x(seite)
    m.sweep([(0.010, yv, 0.030), (0.004, yv, 0.034), (-0.004, yv, 0.034), (-0.010, yv, 0.030)],
            rechteck(-0.002, -0.002, 0.002, 0.002), rahmen, normale=Y_ACHSE, deckel=(False, False), glatt=50)
    # Bügel: der rechte liegt näher an den Gläsern, der linke dahinter; die Enden sind nach unten gebogen
    prof = rechteck(-0.001, -0.002, 0.001, 0.002)
    m.sweep([(0.061, -0.008, 0.034), (0.057, -0.003, 0.034), (-0.040, -0.003, 0.033),
             (-0.054, -0.002, 0.027), (-0.057, -0.001, 0.016), (-0.056, 0.0, 0.006)],
            prof, rahmen, deckel=(False, True), glatt=50, start_oben=Z_ACHSE)
    m.sweep([(-0.061, -0.008, 0.034), (-0.057, 0.003, 0.034), (0.040, 0.003, 0.033),
             (0.054, 0.004, 0.027), (0.057, 0.005, 0.016), (0.056, 0.006, 0.006)],
            prof, rahmen, deckel=(False, True), glatt=50, start_oben=Z_ACHSE)


# ------------------------------------------------------------------------------
# Kopfhörer: steht auf den Muscheln, Bügel oben, rote Polster innen
# ------------------------------------------------------------------------------


@modell("kopfhoerer")
def kopfhoerer(m):
    schale = material("plastik", "schwarz")
    polster = material("stoff", "rot")
    tuch = material("stoff", "schwarz")
    alu = material("metall", "alu")
    seg = 10
    k = flach_radius(1.0, seg)
    # (Radius, Abstand von der Außenseite nach innen): Deckel, Schale, Polster, Lautsprecherstoff
    prof = [(0.0, 0.0), (0.028, 0.0), (0.037, 0.008), (0.037, 0.020), (0.040, 0.027), (0.033, 0.039),
            (0.018, 0.039), (0.0, 0.035)]
    mats = [schale, schale, schale, polster, polster, polster, tuch]

    def seite():
        M = T(0.100, 0.0, 0.040) @ R(-90, "Y")             # lokale Z-Achse nach innen (−X), eine Fläche unten
        m.dreh([(r * k, z) for r, z in prof], seg, schale, M=M, glatt=45, mats=mats)
        m.quader((0.082, -0.004, 0.074), (0.088, 0.004, 0.098), alu, ohne="-z +z")          # Halter
    m.beidseitig_x(seite)
    bogen = [(0.085 * math.cos(math.radians(22.5 * i)), 0.0, 0.095 + 0.070 * math.sin(math.radians(22.5 * i)))
             for i in range(9)]
    m.sweep(bogen, rechteck(-0.003, -0.015, 0.003, 0.015), schale, normale=Y_ACHSE,
            mats=[schale, schale, schale, polster], glatt=50)


# ------------------------------------------------------------------------------
# Kappe: liegt mit dem Kopfteil nach oben, Schirm nach vorne (−Y)
# ------------------------------------------------------------------------------


@modell("cap")
def cap(m):
    stoff = material("stoff", "gruen")
    naht = material("stoff", "dunkelgruen")
    rx, ry = 0.090, 0.100
    krone = [(0.0, 0.0), (0.1, 0.0), (0.099, 0.025), (0.093, 0.050), (0.079, 0.075), (0.056, 0.095),
             (0.028, 0.106), (0.0, 0.109)]
    m.dreh(krone, 12, stoff, M=S(rx / 0.1, ry / 0.1, 1.0), glatt=50)
    m.dreh([(0.008, 0.106), (0.007, 0.110), (0.0, 0.112)], 8, stoff, glatt=60)               # Knopf
    # Schirm: innen am Kopfteil (vordere Hälfte), außen ein Halbellipsen-Bogen; an den Seiten nach unten gebogen
    stationen = []
    for i in range(9):
        phi = math.radians(200 + 17.5 * i)
        u = math.pi * i / 8
        s = math.sin(u)
        innen = Vector((rx * math.cos(phi) * 0.97, ry * math.sin(phi) * 0.97, 0.0))
        aussen = Vector((-0.094 * math.cos(u), -0.030 - 0.160 * s, 0.0))
        zi, za = 0.008 + 0.006 * s, 0.004 + 0.006 * s
        stationen.append([(innen.x, innen.y, zi), (aussen.x, aussen.y, za),
                          (aussen.x, aussen.y, za - 0.004), (innen.x, innen.y, zi - 0.004)])
    m.loft(stationen, stoff, zu=True, deckel=(True, True), glatt=40)
    # sechs Lüftungslöcher (je eins pro Stoffbahn)
    for i in range(6):
        phi = math.radians(60 * i)
        p = Vector((rx * 0.79 * math.cos(phi), ry * 0.79 * math.sin(phi), 0.075))
        n = Vector((0.873 * math.cos(phi) / (rx / 0.1), 0.873 * math.sin(phi) / (ry / 0.1), 0.489)).normalized()
        m.zyl(p - n * 0.002, p + n * 0.001, 0.003, 6, naht, deckel=(False, True), glatt=None)
