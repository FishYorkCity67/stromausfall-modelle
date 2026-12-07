# -*- coding: utf-8 -*-
"""
Stromausfall – die zehn wichtigsten Modelle:
fenster, tuer_zarge, tuer_blatt, spind, spind_tuer, schueler_tisch, stuhl, tafel, deckenlampe, heizkoerper.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).
"""
import math

from bau import S, T, R, kreis, material, modell, rechteck, rund_rechteck

Y_ACHSE = (0, 1, 0)


def profil_vorne(b, tiefe, fase, y_hinten=0.0):
    """Stabprofil: px ±b/2, von y_hinten aus tiefe nach vorn (−Y), vordere Ecken gefast.
    Die Rückseite ist die letzte Kante (mit offen=True weglassen)."""
    yv = y_hinten - tiefe
    return [(-b / 2, y_hinten), (-b / 2, yv + fase), (-b / 2 + fase, yv),
            (b / 2 - fase, yv), (b / 2, yv + fase), (b / 2, y_hinten)]


def rechteck_pfad(x0, z0, x1, z1, y=0.0):
    """Geschlossener Pfad in der XZ-Ebene, von vorne (−Y) gesehen gegen den Uhrzeigersinn."""
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


# ------------------------------------------------------------------------------
# Fenster
# ------------------------------------------------------------------------------


@modell("fenster")
def fenster(m):
    glas = material("glas", "#2b3a47", "scheibe")
    rahmen = material("lack", "reinweiss")
    dicht = material("plastik", "hellgrau")
    griff = material("metall", "alu")
    bank = material("plastik", "stein")

    # Glasfläche über das ganze Modul, flach auf der Wandebene, UV 0–1
    m.rf("-y", 0.0, (-1.25, 1.25), (0.95, 2.60), glas)

    # Blendrahmen 7 cm breit, 6,5 cm tief (geschlossener Rahmen mit Gehrung)
    prof = profil_vorne(0.07, 0.065, 0.006)
    m.sweep(rechteck_pfad(-1.215, 0.985, 1.215, 2.565), prof, rahmen, normale=Y_ACHSE, zu=True, offen=True)
    # Kämpfer Z 2,08–2,13 und Mittelpfosten bei X = 0 (unten und oben)
    m.sweep([(-1.18, 0, 2.105), (1.18, 0, 2.105)], profil_vorne(0.05, 0.065, 0.006), rahmen,
            normale=Y_ACHSE, deckel=(False, False), offen=True)
    for z0, z1 in ((1.02, 2.08), (2.13, 2.53)):
        m.sweep([(0, 0, z0), (0, 0, z1)], prof, rahmen, normale=Y_ACHSE, deckel=(False, False), offen=True)

    unten = [(-1.18, 1.02, -0.035, 2.08), (0.035, 1.02, 1.18, 2.08)]
    oben = [(-1.18, 2.13, -0.035, 2.53), (0.035, 2.13, 1.18, 2.53)]

    # Zwei Flügel mit 4,5 cm Flügelrahmen (5 mm vor dem Blendrahmen)
    fl_prof = [(-0.0225, -0.01), (-0.0225, -0.066), (-0.0185, -0.07), (0.0185, -0.07), (0.0225, -0.066)]
    leiste = [(0.0, -0.03), (-0.02, -0.03), (-0.02, 0.0)]          # Glasleiste, liegt innen am Rand
    for x0, z0, x1, z1 in unten:
        m.sweep(rechteck_pfad(x0 + 0.0225, z0 + 0.0225, x1 - 0.0225, z1 - 0.0225), fl_prof, rahmen,
                normale=Y_ACHSE, zu=True, offen=True)
        m.sweep(rechteck_pfad(x0 + 0.045, z0 + 0.045, x1 - 0.045, z1 - 0.045), leiste, dicht,
                normale=Y_ACHSE, zu=True, offen=True)
    for x0, z0, x1, z1 in oben:
        m.sweep(rechteck_pfad(x0, z0, x1, z1), leiste, dicht, normale=Y_ACHSE, zu=True, offen=True)

    # Fenstergriffe am Mittelpfosten (auf dem Flügelrahmen), Hebel zeigt nach unten
    for sx in (-1, 1):
        x = sx * 0.0575
        m.quader((x - 0.015, -0.082, 1.515), (x + 0.015, -0.07, 1.585), griff, fase=0.003, kanten="-y", ohne="+y")
        m.sweep([(x, -0.08, 1.55), (x, -0.1, 1.55), (x, -0.1, 1.43)],
                rechteck(-0.006, -0.009, 0.006, 0.009, 0.002), griff, normale=(1, 0, 0), deckel=(False, True))
        # Bandabdeckungen auf der Scharnierseite
        xb = sx * 1.168
        for z in (1.07, 2.03):
            m.quader((xb - 0.009, -0.082, z - 0.03), (xb + 0.009, -0.065, z + 0.03), dicht,
                     fase=0.003, kanten="-y", ohne="+y")

    # Fensterbank innen, Z 0,90–0,95, 24 cm tief, Vorderkanten gefast
    m.sweep([(-1.25, 0, 0), (1.25, 0, 0)],
            [(0.0, 0.95), (-0.235, 0.95), (-0.24, 0.945), (-0.24, 0.905), (-0.235, 0.90), (0.0, 0.90)],
            bank, normale=(0, 0, 1), offen=True)


# ------------------------------------------------------------------------------
# Türen
# ------------------------------------------------------------------------------


@modell("tuer_zarge")
def tuer_zarge(m):
    stahl = material("lack", "grau")
    dicht = material("plastik", "schwarz")
    f = 0.004
    # Profil: px zeigt in die Öffnung, py = Y. Anschlag (3,5 cm) hinter dem Türblatt mit Gummidichtung.
    prof = [(-0.035, -0.07 + f), (-0.035 + f, -0.07), (0.035 - f, -0.07), (0.035, -0.07 + f),
            (0.035, 0.0225), (0.07, 0.0225), (0.07, 0.0425), (0.035, 0.0425),
            (0.035, 0.07 - f), (0.035 - f, 0.07), (-0.035 + f, 0.07), (-0.035, 0.07 - f)]
    mats = [stahl] * len(prof)
    mats[4] = dicht                                   # Vorderseite des Anschlags
    m.sweep([(-0.585, 0, 0), (-0.585, 0, 2.185), (0.585, 0, 2.185), (0.585, 0, 0)], prof, stahl,
            normale=Y_ACHSE, deckel=(False, False), mats=mats)
    m.punkt("tuer_blatt", (-0.52, 0.0, 0.0))


@modell("tuer_blatt")
def tuer_blatt(m):
    holz = material("holz", "ahorn")
    glas = material("glas", "#2b3a47", "scheibe")
    griff = material("chrom", "edelstahl")
    blech = material("metall", "edelstahl")
    schwarz = material("plastik", "schwarz")
    B, D, H, f = 1.04, 0.0225, 2.12, 0.005
    gx0, gx1, gz0, gz1 = 0.455, 0.585, 0.90, 1.95

    # Blatt: Vorder- und Rückseite mit Ausschnitt für den Glasstreifen
    vorne = [[(f, -D, f), (B - f, -D, f), (gx1, -D, gz0), (gx0, -D, gz0)],
             [(B - f, -D, f), (B - f, -D, H - f), (gx1, -D, gz1), (gx1, -D, gz0)],
             [(B - f, -D, H - f), (f, -D, H - f), (gx0, -D, gz1), (gx1, -D, gz1)],
             [(f, -D, H - f), (f, -D, f), (gx0, -D, gz0), (gx0, -D, gz1)]]
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            for q in vorne:
                m.poly(q, holz, (0, -1, 0))
    # Kante rundum mit Fase
    m.sweep(rechteck_pfad(f, f, B - f, H - f), [(0.0, -D), (f, -D + f), (f, D - f), (0.0, D)], holz,
            normale=Y_ACHSE, zu=True, offen=True)
    # Laibung des Ausschnitts
    m.rf("+z", gz0, (gx0, gx1), (-D, D), holz)
    m.rf("-z", gz1, (gx0, gx1), (-D, D), holz)
    m.rf("+x", gx0, (-D, D), (gz0, gz1), holz)
    m.rf("-x", gx1, (-D, D), (gz0, gz1), holz)
    # Glas (beidseitig, je UV 0–1) und Glasleisten auf beiden Seiten
    m.rf("-y", 0.0, (gx0, gx1), (gz0, gz1), glas)
    m.rf("+y", 0.0, (gx0, gx1), (gz0, gz1), glas)
    for sy in (1, -1):
        with m.trafo(S(1, sy, 1)):
            m.sweep(rechteck_pfad(gx0, gz0, gx1, gz1), [(0.0, -D), (0.0, -D - 0.01), (0.02, -D - 0.01), (0.02, -D)],
                    blech, normale=Y_ACHSE, zu=True, offen=True)
            # Kurzschild, Drücker (U-Form) und Schlüsselloch – auf beiden Seiten
            m.sweep([(0, -D, 0), (0, -0.031, 0)], rund_rechteck(0.9525, 0.925, 0.9975, 1.105, 0.012, seg=1),
                    griff, normale=(0, 0, 1), deckel=(False, True))
            m.rohr([(0.975, -0.027, 1.03), (0.975, -0.085, 1.03), (0.845, -0.085, 1.03)], 0.0095, 8, griff,
                   deckel=(False, True))
            m.rf("-y", -0.032, (0.972, 0.978), (0.948, 0.968), schwarz)
    # Trittblech unten (Flurseite)
    m.quader((0.03, -D - 0.002, 0.0), (1.01, -D, 0.20), blech, ohne="+y -z")
    # Bänder am Scharnier (Drehachse = Ursprung)
    for z in (0.18, 1.82):
        m.zyl((0, 0, z), (0, 0, z + 0.10), 0.009, 8, blech)


# ------------------------------------------------------------------------------
# Spind
# ------------------------------------------------------------------------------


@modell("spind")
def spind(m):
    korpus = material("metall", "lichtgrau")
    sockel = material("metall", "anthrazit")
    stange = material("chrom", "chrom")
    v = -0.42                                               # Vorderkante; die Tür sitzt bündig darin
    # Seitenwände (Vorderkante außen gefast – zwischen zwei Spinden entsteht eine feine Fuge)
    m.quader((-0.25, v, 0.06), (-0.24, 0.0, 1.86), korpus, fase=0.003, kanten="-y&-x -y&+z", ohne="+y")
    m.quader((0.24, v, 0.06), (0.25, 0.0, 1.86), korpus, fase=0.003, kanten="-y&+x -y&+z", ohne="+y")
    # Deckel, Boden, Rückwand
    m.quader((-0.24, v, 1.84), (0.24, 0.0, 1.86), korpus, fase=0.003, kanten="-y&+z", ohne="+y -x +x")
    m.quader((-0.24, v, 0.06), (0.24, 0.0, 0.08), korpus, ohne="+y -x +x")
    m.rf("-y", -0.005, (-0.24, 0.24), (0.08, 1.84), korpus)
    # Hutboden mit umgekanteter Vorderkante, Kleiderstange, zwei Haken
    m.quader((-0.24, -0.39, 1.50), (0.24, -0.005, 1.515), korpus, ohne="-x +x +y")
    m.quader((-0.24, -0.39, 1.485), (0.24, -0.384, 1.50), korpus, ohne="-x +x +z")
    m.rohr([(-0.24, -0.22, 1.44), (0.24, -0.22, 1.44)], 0.0095, 8, stange)
    for x in (-0.12, 0.12):
        m.rohr([(x, -0.005, 1.25), (x, -0.045, 1.25), (x, -0.06, 1.275)], 0.004, 8, stange, deckel=(False, True))
    # Schließblech an der rechten Seitenwand
    m.quader((0.232, -0.40, 0.90), (0.24, -0.37, 1.00), stange, ohne="+x -y")
    # Sockel 6 cm, dunkel, 2 cm zurückgesetzt
    m.quader((-0.25, -0.40, 0.0), (0.25, 0.0, 0.06), sockel, ohne="+y -z +z")
    # Hier sitzt die Spindtür (2 cm dick): Scharnier unten links, Rückseite bei Y −0,40,
    # Vorderseite bündig mit der Korpus-Vorderkante bei Y −0,42
    m.punkt("spind_tuer", (-0.24, v + 0.02, 0.08))


@modell("spind_tuer")
def spind_tuer(m):
    lack = material("lack", "#3d7cc0", "spindblau")
    schloss = material("metall", "anthrazit")
    schwarz = material("plastik", "schwarz")
    weiss = material("plastik", "reinweiss")
    schild = material("schild", "reinweiss")
    B, D, H = 0.48, 0.02, 1.76
    sx0, sx1 = 0.14, 0.34                                   # Schlitzbereich
    tiefe = 0.004
    gruppen = [(0.17, 0.20, 0.23), (1.43, 1.46, 1.49)]     # Schlitzmitten unten und oben
    halb = 0.006

    # Vorderseite: linker und rechter Streifen, mittlere Spalte zwischen den Schlitzen
    m.rf("-y", -D, (0.0, sx0), (0.0, H), lack)
    m.rf("-y", -D, (sx1, B), (0.0, H), lack)
    kanten = [0.0]
    for g in gruppen:
        for zc in g:
            kanten += [zc - halb, zc + halb]
    kanten.append(H)
    for i in range(0, len(kanten), 2):
        m.rf("-y", -D, (sx0, sx1), (kanten[i], kanten[i + 1]), lack)
    # Lüftungsschlitze als echte V-Vertiefungen
    yt = -D + tiefe
    for g in gruppen:
        for zc in g:
            a, b = zc - halb, zc + halb
            m.poly([(sx0, -D, b), (sx1, -D, b), (sx1, yt, zc), (sx0, yt, zc)], lack, (0, -1, -1))
            m.poly([(sx0, yt, zc), (sx1, yt, zc), (sx1, -D, a), (sx0, -D, a)], lack, (0, -1, 1))
            m.poly([(sx0, -D, b), (sx0, yt, zc), (sx0, -D, a)], lack, (1, 0, 0))
            m.poly([(sx1, -D, b), (sx1, yt, zc), (sx1, -D, a)], lack, (-1, 0, 0))
    # Rückseite (sichtbar, wenn die Tür offen ist) und Kanten
    m.rf("+y", 0.0, (0.0, B), (0.0, H), lack)
    m.rf("-x", 0.0, (-D, 0.0), (0.0, H), lack)
    m.rf("+x", B, (-D, 0.0), (0.0, H), lack)
    m.rf("+z", H, (0.0, B), (-D, 0.0), lack)
    m.rf("-z", 0.0, (0.0, B), (-D, 0.0), lack)
    # Zahlenschloss: Gehäuse, Sichtfenster, drei Zahlenräder
    m.quader((0.395, -0.034, 0.90), (0.455, -D, 1.00), schloss, ohne="+y")
    m.rf("-y", -0.035, (0.403, 0.447), (0.935, 0.965), schwarz)
    for i in range(3):
        x0 = 0.407 + i * 0.0125
        m.quader((x0, -0.039, 0.94), (x0 + 0.010, -0.035, 0.96), weiss, ohne="+y -x +x")
    # Griff
    m.quader((0.41, -0.045, 0.74), (0.44, -D, 0.86), schloss, ohne="+y")
    # Namensschild mit Halter
    m.quader((0.185, -0.023, 1.595), (0.295, -D, 1.645), schloss, ohne="+y -y")
    m.rf("-y", -0.024, (0.19, 0.29), (1.60, 1.64), schild)


# ------------------------------------------------------------------------------
# Klassenzimmer: Tisch, Stuhl, Tafel
# ------------------------------------------------------------------------------


@modell("schueler_tisch")
def schueler_tisch(m):
    holz = material("holz", "buche")
    gestell = material("metall", "anthrazit")
    gleiter = material("plastik", "schwarz")
    # Platte 1,30 × 0,60, Oberkante 0,75, obere Kanten gefast
    m.quader((-0.65, -0.30, 0.725), (0.65, 0.30, 0.75), holz, fase=0.004, kanten="+z")
    # Vier Beine (Vierkantrohr mit runden Kanten) auf Gleitern
    for x in (-0.60, 0.60):
        for y in (-0.25, 0.25):
            m.sweep([(x, y, 0.012), (x, y, 0.725)], rechteck(-0.0175, -0.0175, 0.0175, 0.0175, 0.006), gestell,
                    normale=Y_ACHSE, deckel=(False, False))
            m.quader((x - 0.019, y - 0.019, 0.0), (x + 0.019, y + 0.019, 0.012), gleiter, ohne="-z +z")
    # Zarge: Seiten (bilden zugleich die Seitenwände des Ablagefachs) und hinten
    for x in (-0.60, 0.60):
        m.quader((x - 0.01, -0.2325, 0.60), (x + 0.01, 0.2325, 0.725), gestell, ohne="+z -y +y")
    m.quader((-0.5825, 0.24, 0.665), (0.5825, 0.26, 0.725), gestell, ohne="+z -x +x")
    # Ablagefach: Boden mit aufgekanteter Vorderkante, Rückwand
    m.quader((-0.59, -0.08, 0.60), (0.59, 0.24, 0.605), gestell, ohne="-x +x +y")
    m.quader((-0.59, -0.085, 0.605), (0.59, -0.08, 0.625), gestell, ohne="-x +x -z")
    m.rf("-y", 0.24, (-0.59, 0.59), (0.605, 0.665), gestell)
    # Taschenhaken an beiden Seiten
    for sx in (-1, 1):
        m.rohr([(sx * 0.61, 0.0, 0.66), (sx * 0.635, 0.0, 0.66), (sx * 0.645, 0.0, 0.685)], 0.004, 8, gestell,
               deckel=(False, True))


@modell("stuhl")
def stuhl(m):
    schale = material("plastik", "orange")
    rohr = material("metall", "anthrazit")
    # Sitz 0,42 × 0,40, leicht gemuldet, Vorderkante abgerundet (Profil in Y/Z, entlang X gezogen)
    sitz = [(-0.192, 0.424), (-0.14, 0.433), (0.19, 0.435), (0.20, 0.446), (0.185, 0.452),
            (0.02, 0.445), (-0.15, 0.450), (-0.195, 0.444), (-0.20, 0.432)]
    m.sweep([(-0.21, 0, 0), (0.21, 0, 0)], sitz, schale, normale=(0, 0, 1), glatt=45)
    # Lehne: im Grundriss gebogen, 7° nach hinten geneigt
    rk = 0.45
    xs = [-0.20 + 0.08 * i for i in range(6)]
    innen = [(x, 0.22 - x * x / (2 * rk)) for x in xs]
    aussen = [(x, y + 0.012) for x, y in reversed(innen)]
    neigung = T(0, 0.19, 0.63) @ R(-7, "X") @ T(0, -0.19, -0.63)
    with m.trafo(neigung):
        m.sweep([(0, 0, 0.63), (0, 0, 0.862)], innen + aussen, schale, normale=Y_ACHSE, glatt=40)
    # Gestell aus Rundrohr Ø 22 mm
    for sx in (-1, 1):
        x = sx * 0.19
        m.rohr([(x, 0.225, 0.0), (x, 0.19, 0.44), (x, 0.226, 0.855)], 0.011, 8, rohr, deckel=(False, True),
               schnitt=((0, 0, 1), None))
        m.rohr([(x, -0.195, 0.0), (x, -0.178, 0.405), (x, -0.152, 0.428), (x, 0.185, 0.43)], 0.011, 8, rohr,
               schnitt=((0, 0, 1), None))
    m.rohr([(-0.19, -0.12, 0.428), (0.19, -0.12, 0.428)], 0.011, 8, rohr)


@modell("tafel")
def tafel(m):
    flaeche = material("tafel", "tafelgruen")
    alu = material("metall", "alu")
    kreide = material("stoff", "reinweiss")
    gelb = material("stoff", "gelb")
    # Alurahmen 3 cm, Schreibfläche 1,5 cm zurückgesetzt
    prof = [(-0.015, 0.0), (-0.015, -0.046), (-0.011, -0.05), (0.011, -0.05), (0.015, -0.046), (0.015, 0.0)]
    m.sweep(rechteck_pfad(-1.985, 0.855, 1.985, 2.145), prof, alu, normale=Y_ACHSE, zu=True, offen=True)
    m.rf("-y", -0.035, (-1.97, 1.97), (0.87, 2.13), flaeche)
    # Kreideablage (Profil in Y/Z, entlang X)
    rinne = [(-0.12, 0.84), (-0.05, 0.84), (-0.05, 0.88), (-0.054, 0.88), (-0.054, 0.846),
             (-0.114, 0.846), (-0.114, 0.866), (-0.12, 0.866)]
    m.sweep([(-1.80, 0, 0), (1.80, 0, 0)], rinne, alu, normale=(0, 0, 1))
    # Kreide (zwei weiße, eine gelbe) und Schwamm
    for x, mat, w in ((-0.9, kreide, 8), (-0.75, kreide, -12), (0.35, gelb, 4)):
        p0 = (x, -0.085, 0.851)
        a = math.radians(w)
        p1 = (x + 0.08 * math.cos(a), -0.085 + 0.08 * math.sin(a), 0.851)
        m.zyl(p0, p1, 0.005, 8, mat)
    m.quader((1.10, -0.11, 0.846), (1.21, -0.058, 0.88), gelb, fase=0.006)


# ------------------------------------------------------------------------------
# Decke und Heizung
# ------------------------------------------------------------------------------


@modell("deckenlampe")
def deckenlampe(m):
    gehaeuse = material("metall", "weiss")
    raster = material("metall", "alu")
    abdeckung = material("leuchtend", "#f3f6f8", "lampe_aus", emit=0.0)
    # Gehäuse: Seiten, Fase, unterer Rand und Innenwand bis zur Abdeckung (Pfad von oben gegen den Uhrzeigersinn)
    pfad = [(-0.645, -0.145, 0), (0.645, -0.145, 0), (0.645, 0.145, 0), (-0.645, 0.145, 0)]
    prof = [(0.0, 3.0), (0.0, 2.919), (0.004, 2.915), (0.025, 2.915), (0.025, 2.94)]
    m.sweep(pfad, prof, gehaeuse, normale=(0, 0, 1), zu=True, offen=True)
    # Abdeckung (leuchtet erst, wenn der Strom zurückkommt)
    m.rf("-z", 2.94, (-0.62, 0.62), (-0.12, 0.12), abdeckung)
    # Querlamellen (V-förmig) und Mittelreflektor
    for i in range(15):
        x = -0.56 + 0.08 * i
        m.poly([(x - 0.008, -0.12, 2.94), (x, -0.12, 2.917), (x, 0.12, 2.917), (x - 0.008, 0.12, 2.94)],
               raster, (-1, 0, -1))
        m.poly([(x, -0.12, 2.917), (x + 0.008, -0.12, 2.94), (x + 0.008, 0.12, 2.94), (x, 0.12, 2.917)],
               raster, (1, 0, -1))
    m.poly([(-0.62, -0.012, 2.94), (0.62, -0.012, 2.94), (0.62, 0.0, 2.925), (-0.62, 0.0, 2.925)], raster, (0, -1, -1))
    m.poly([(-0.62, 0.0, 2.925), (0.62, 0.0, 2.925), (0.62, 0.012, 2.94), (-0.62, 0.012, 2.94)], raster, (0, 1, -1))


@modell("heizkoerper")
def heizkoerper(m):
    weiss = material("metall", "weiss")
    kopf = material("plastik", "reinweiss")
    ventil = material("chrom", "chrom")
    # Gliederheizkörper: Grundriss mit 26 Gliedern, von Z 0,22 bis 0,72 gezogen, Rückseite offen
    x0, teil, n = -0.85, 0.06, 26
    prof = [(x0, -0.035), (x0, -0.084)]
    for i in range(n):
        a = x0 + i * teil
        prof += [(a + 0.008, -0.10), (a + teil - 0.008, -0.10), (a + teil, -0.084)]
    prof.append((x0 + n * teil, -0.035))
    m.sweep([(0, 0, 0.22), (0, 0, 0.72)], prof, weiss, normale=Y_ACHSE, offen=True, deckel=(False, True))
    xr = x0 + n * teil                                     # rechte Kante = 0,71
    # Ventil oben rechts mit Thermostatkopf, Anschluss in die Wand, Entlüfter oben links
    m.rohr([(xr, -0.06, 0.66), (xr + 0.05, -0.06, 0.66)], 0.011, 8, weiss)
    m.zyl((xr + 0.05, -0.06, 0.61), (xr + 0.05, -0.06, 0.70), 0.016, 8, ventil)
    m.rohr([(xr + 0.05, -0.06, 0.63), (xr + 0.05, 0.0, 0.63)], 0.011, 8, weiss)
    m.zyl((xr + 0.066, -0.06, 0.66), (0.85, -0.06, 0.66), 0.026, 10, kopf)
    m.zyl((x0 + 0.03, -0.06, 0.72), (x0 + 0.03, -0.06, 0.725), 0.006, 8, ventil, deckel=(False, True))
