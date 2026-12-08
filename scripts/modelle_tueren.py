# -*- coding: utf-8 -*-
"""
Stromausfall – Fenster und Türen (Rest): Türschild, Notausgangstür, Glastür, Notausgang-Schilder.
Maße in Metern, Blender-Achsen (Z oben, Vorderseite −Y, Wand = Ebene Y = 0).

Rahmen entstehen als sweep eines Profils (px, py) entlang eines Pfads in der XZ-Ebene (normale = +Y):
  Pfad gegen den Uhrzeigersinn (von vorne gesehen, rechteck_xz): px > 0 zeigt nach außen
  Pfad links hoch, oben rüber, rechts runter (offene Zarge):     px > 0 zeigt in die Öffnung
py ist die Tiefe (negativ = in den Raum). Mit offen=True fällt die letzte Profilkante weg (Rückseite).
"""
from bau import material, modell, rechteck_xz

Y_ACHSE = (0, 1, 0)


# ------------------------------------------------------------------------------
# Türschild neben der Klassenzimmertür
# ------------------------------------------------------------------------------


@modell("tuer_schild")
def tuer_schild(m):
    alu = material("metall", "alu")
    schild = material("schild", "reinweiss")
    # Aluprofil 8 mm breit, 10 mm tief; die Schildfläche liegt 2 mm hinter der Vorderkante
    prof = [(-0.004, -0.008), (-0.004, -0.009), (-0.003, -0.010), (0.001, -0.010), (0.004, -0.007), (0.004, 0.0)]
    m.sweep(rechteck_xz(-0.216, 1.499, 0.216, 1.601, 0.0), prof, alu, normale=Y_ACHSE, zu=True, offen=True)
    m.rf("-y", -0.008, (-0.212, 0.212), (1.503, 1.597), schild)


# ------------------------------------------------------------------------------
# Notausgangstür aus Stahl, geschlossen, mit roter Panikstange
# ------------------------------------------------------------------------------


@modell("stahltuer")
def stahltuer(m):
    blatt = material("lack", "grau")
    zarge = material("lack", "mittelgrau")
    rot = material("lack", "signalrot")
    alu = material("metall", "alu")
    schwarz = material("plastik", "schwarz")
    # Zarge 5 cm breit, 5 cm tief (px zeigt in die Öffnung 1,00 × 2,10)
    prof = [(-0.025, 0.0), (-0.025, -0.045), (-0.02, -0.05), (0.021, -0.05), (0.025, -0.046), (0.025, 0.0)]
    m.sweep([(-0.525, 0, 0), (-0.525, 0, 2.125), (0.525, 0, 2.125), (0.525, 0, 0)], prof, zarge,
            normale=Y_ACHSE, deckel=(False, False), offen=True)
    # Türblatt 4 cm, rundum 3 mm Luft zur Zarge
    m.quader((-0.497, -0.04, 0.0), (0.497, 0.0, 2.097), blatt, fase=0.004, kanten="-y", ohne="+y -z")
    # Panikstange: zwei Gehäuse, dazwischen die Druckstange auf Z 1,0
    for x0, x1 in ((-0.445, -0.375), (0.29, 0.445)):
        m.quader((x0, -0.125, 0.955), (x1, -0.04, 1.045), rot, fase=0.006, kanten="-y", ohne="+y")
    m.zyl((-0.375, -0.105, 1.0), (0.29, -0.105, 1.0), 0.018, 10, rot, deckel=(False, False))
    # Schließzylinder unter dem Schlossgehäuse
    m.zyl((0.40, -0.04, 0.88), (0.40, -0.047, 0.88), 0.02, 10, alu, deckel=(False, True), glatt=None)
    m.rf("-y", -0.048, (0.398, 0.402), (0.872, 0.888), schwarz)
    # Obentürschließer auf dem Blatt, Gleitschiene auf der Zarge, Arm dazwischen
    m.quader((-0.43, -0.095, 1.985), (-0.13, -0.04, 2.055), alu, fase=0.006, kanten="-y +z", ohne="+y")
    m.quader((-0.40, -0.075, 2.108), (-0.02, -0.05, 2.138), alu, fase=0.003, kanten="-y", ohne="+y")
    m.stab((-0.16, -0.08, 2.03), (-0.05, -0.08, 2.12), 0.02, 0.008, alu, normale=Y_ACHSE)


# ------------------------------------------------------------------------------
# Haupteingang: Glas-Doppeltür
# ------------------------------------------------------------------------------


@modell("glastuer")
def glastuer(m):
    alu = material("metall", "dunkelalu")
    glas = material("glas", "#2b3a47", "scheibe")
    griff = material("chrom", "edelstahl")
    schwelle = material("metall", "alu")
    # Blendrahmen 5 cm um die Öffnung 2,00 × 2,40 (px zeigt in die Öffnung)
    prof = [(-0.025, 0.0), (-0.025, -0.066), (-0.021, -0.07), (0.021, -0.07), (0.025, -0.066), (0.025, 0.0)]
    m.sweep([(-1.025, 0, 0), (-1.025, 0, 2.425), (1.025, 0, 2.425), (1.025, 0, 0)], prof, alu,
            normale=Y_ACHSE, deckel=(False, False), offen=True)
    # Bodenschwelle 15 mm hoch, vorne abgeschrägt
    m.rf("+z", 0.015, (-1.0, 1.0), (-0.06, 0.0), schwelle)
    m.poly([(-1.0, -0.09, 0.0), (1.0, -0.09, 0.0), (1.0, -0.06, 0.015), (-1.0, -0.06, 0.015)], schwelle, (0, -1, 1))
    # Zwei Flügel mit 5-cm-Rahmen (px > 0 nach außen), Glas in der Mitte der Profiltiefe, je UV 0–1
    fl = [(-0.025, -0.01), (-0.025, -0.058), (-0.021, -0.062), (0.021, -0.062), (0.025, -0.058), (0.025, -0.01)]
    for x0, x1 in ((-1.0, -0.002), (0.002, 1.0)):
        m.sweep(rechteck_xz(x0 + 0.025, 0.04, x1 - 0.025, 2.375, 0.0), fl, alu, normale=Y_ACHSE, zu=True, offen=True)
        m.rf("-y", -0.036, (x0 + 0.05, x1 - 0.05), (0.065, 2.35), glas)
    # Stoßgriffe: senkrechte Edelstahlstangen auf den beiden mittleren Rahmenhölzern
    for sx in (-1, 1):
        x = sx * 0.03
        m.zyl((x, -0.118, 0.60), (x, -0.118, 1.60), 0.016, 10, griff)
        for z in (0.75, 1.45):
            m.zyl((x, -0.062, z), (x, -0.104, z), 0.01, 8, griff, deckel=(False, False))


# ------------------------------------------------------------------------------
# Notausgang-Schilder: weißes Gehäuse, grüne Leuchtfläche, davor die Bildfläche fürs Piktogramm
# ------------------------------------------------------------------------------


def notausgang_flaechen(m, licht, bild, x0, z0, x1, z1, y, seite):
    """Leuchtfläche (ganzes Fenster) und 2 mm davor die Bildfläche, 8 mm schmaler – rundum bleibt
    ein grüner Leuchtrand sichtbar. seite = "-y" (Vorderseite) oder "+y" (Rückseite)."""
    s = -1 if seite == "-y" else 1
    m.rf(seite, s * y, (x0, x1), (z0, z1), licht)
    m.rf(seite, s * (y + 0.002), (x0 + 0.008, x1 - 0.008), (z0 + 0.008, z1 - 0.008), bild)


@modell("notausgang_schild")
def notausgang_schild(m):
    weiss = material("plastik", "reinweiss")
    licht = material("leuchtend", "notgruen", "notausgang", emit=1.2)
    bild = material("schild", "notgruen")
    # Gehäuse 0,60 × 0,15 × 0,05: Rahmen 2 cm breit, Fenster 0,56 × 0,11, Mitte Z 2,40
    prof = [(-0.01, -0.042), (-0.01, -0.048), (-0.008, -0.05), (0.006, -0.05), (0.01, -0.046), (0.01, 0.0)]
    m.sweep(rechteck_xz(-0.29, 2.335, 0.29, 2.465, 0.0), prof, weiss, normale=Y_ACHSE, zu=True, offen=True)
    notausgang_flaechen(m, licht, bild, -0.28, 2.345, 0.28, 2.455, 0.042, "-y")


@modell("notausgang_haengend")
def notausgang_haengend(m):
    weiss = material("plastik", "reinweiss")
    licht = material("leuchtend", "notgruen", "notausgang", emit=1.2)
    bild = material("schild", "notgruen")
    stange = material("metall", "alu")
    # dasselbe Gehäuse, 5 cm tief mittig auf Y = 0, Mitte Z 2,50, auf beiden Seiten ein Fenster
    prof = [(-0.01, -0.017), (-0.01, -0.023), (-0.008, -0.025), (0.006, -0.025), (0.01, -0.021),
            (0.01, 0.021), (0.006, 0.025), (-0.008, 0.025), (-0.01, 0.023), (-0.01, 0.017)]
    m.sweep(rechteck_xz(-0.29, 2.435, 0.29, 2.565, 0.0), prof, weiss, normale=Y_ACHSE, zu=True, offen=True)
    for seite in ("-y", "+y"):
        notausgang_flaechen(m, licht, bild, -0.28, 2.445, 0.28, 2.555, 0.017, seite)
    # zwei Stangen bis zur Decke mit Deckenrosetten
    for x in (-0.20, 0.20):
        m.zyl((x, 0.0, 2.575), (x, 0.0, 2.99), 0.004, 8, stange, deckel=(False, False))
        m.zyl((x, 0.0, 2.99), (x, 0.0, 3.0), 0.02, 10, weiss, deckel=(True, False), glatt=None)
