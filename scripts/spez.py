# -*- coding: utf-8 -*-
"""
Stromausfall – Vorgaben für alle Modelle (ohne Blender nutzbar).

Pro Modell:
  name    Anzeigename
  block   Gruppe für Commits und README
  art     frei       Ursprung unten in der Mitte der Grundfläche, Vorderseite −Y
          wand       Ursprung auf dem Boden, mittig in X, an der Wand (Y = 0), Ding bei Y < 0
          zarge      wie wand, aber mittig AUF der Wandebene (Y −0,07 … +0,07)
          scharnier  Ursprung am Scharnier unten, Blatt geschlossen entlang +X
          decke      hängt an der Decke (Z = 3,0), Ursprung auf dem Boden darunter
  max     höchstens so viele Dreiecke
  box     erwartete Grenzen in Metern (x0, y0, z0, x1, y1, z1); None = nicht prüfen
  tol     erlaubte Abweichung der Grenzen in Metern
"""

MAX_JSON_BYTES = int(2.5 * 1000 * 1000)
MAX_MATERIALIEN = 6
MAX_ECKEN_PRO_TEIL = 65000

MATERIALIEN = ("holz", "metall", "lack", "plastik", "keramik", "chrom", "stoff",
               "glas", "leuchtend", "tafel", "buecher", "schild")
UV_NULL_EINS = ("glas", "leuchtend", "tafel", "schild")   # UV 0–1 über die Fläche
BUECHER_HOEHE = 0.32

N = None


def _m(mid, name, block, art, mx, box, tol=0.02):
    return mid, {"name": name, "block": block, "art": art, "max": mx, "box": box, "tol": tol}


# Reihenfolge = Bau-Reihenfolge (zuerst die wichtigsten zehn)
_LISTE = [
    # --- Block 1: am wichtigsten ---------------------------------------------------
    _m("fenster", "Fenstermodul", "Fenster und Türen", "wand", 900,
       (-1.25, -0.24, 0.90, 1.25, 0.0, 2.60), 0.005),
    _m("tuer_zarge", "Stahlzarge", "Fenster und Türen", "zarge", 200,
       (-0.62, -0.07, 0.0, 0.62, 0.07, 2.22), 0.005),
    _m("tuer_blatt", "Klassenzimmertür", "Fenster und Türen", "scharnier", 300,
       (-0.01, -0.09, 0.0, 1.04, 0.09, 2.12), 0.02),
    _m("spind", "Spind", "Flur", "wand", 260,
       (-0.25, -0.42, 0.0, 0.25, 0.0, 1.86), 0.005),
    _m("spind_tuer", "Spindtür", "Flur", "scharnier", 120,
       (0.0, -0.035, 0.0, 0.48, 0.0, 1.76), 0.01),
    _m("schueler_tisch", "Schülertisch", "Klassenzimmer", "frei", 260,
       (-0.67, -0.30, 0.0, 0.67, 0.30, 0.75), 0.03),
    _m("stuhl", "Schulstuhl", "Klassenzimmer", "frei", 300,
       (-0.21, -0.23, 0.0, 0.21, 0.23, 0.86), 0.03),
    _m("tafel", "Tafel", "Klassenzimmer", "wand", 1200,
       (-2.0, -0.12, 0.84, 2.0, 0.0, 2.16), 0.03),
    _m("deckenlampe", "Rasterleuchte", "Fenster und Türen", "decke", 120,
       (-0.645, -0.145, 2.915, 0.645, 0.145, 3.0), 0.003),
    _m("heizkoerper", "Heizkörper", "Fenster und Türen", "wand", 400,
       (-0.85, -0.10, 0.22, 0.85, 0.0, 0.72), 0.01),
    # --- Block 2: verlorene Sachen ---------------------------------------------------
    _m("handy", "Handy", "Verlorene Sachen", "frei", 400, (-0.04, -0.08, 0.0, 0.04, 0.08, 0.012), 0.006),
    _m("schluessel", "Schlüsselbund", "Verlorene Sachen", "frei", 400, (-0.10, -0.06, 0.0, 0.10, 0.06, 0.01), 0.04),
    _m("federmaeppchen", "Federmäppchen", "Verlorene Sachen", "frei", 400, (-0.11, -0.04, 0.0, 0.11, 0.04, 0.07), 0.02),
    _m("turnbeutel", "Turnbeutel", "Verlorene Sachen", "frei", 400, (-0.17, -0.21, 0.0, 0.17, 0.21, 0.05), 0.05),
    _m("taschenrechner", "Taschenrechner", "Verlorene Sachen", "frei", 400, (-0.045, -0.08, 0.0, 0.045, 0.08, 0.02), 0.006),
    _m("brille", "Brille", "Verlorene Sachen", "frei", 400, (-0.07, -0.025, 0.0, 0.07, 0.025, 0.045), 0.02),
    _m("trinkflasche", "Trinkflasche", "Verlorene Sachen", "frei", 400, (-0.035, -0.035, 0.0, 0.035, 0.035, 0.235), 0.01),
    _m("kopfhoerer", "Kopfhörer", "Verlorene Sachen", "frei", 400, (-0.10, -0.04, 0.0, 0.10, 0.04, 0.17), 0.015),
    _m("cap", "Kappe", "Verlorene Sachen", "frei", 400, (-0.09, -0.145, 0.0, 0.09, 0.145, 0.11), 0.02),
    _m("ball", "Fußball", "Verlorene Sachen", "frei", 400, (-0.11, -0.11, 0.0, 0.11, 0.11, 0.22), 0.004),
    _m("batterie", "Batterie (Typ D)", "Verlorene Sachen", "frei", 400, (-0.05, -0.0225, 0.0, 0.05, 0.0225, 0.045), 0.004),
    # --- Wände, Fenster, Türen (Rest) ------------------------------------------------
    _m("tuer_schild", "Türschild", "Fenster und Türen", "wand", 1200, (-0.22, -0.01, 1.495, 0.22, 0.0, 1.605), 0.005),
    _m("stahltuer", "Notausgangstür", "Fenster und Türen", "wand", 1200, (-0.55, -0.13, 0.0, 0.55, 0.0, 2.15), 0.03),
    _m("glastuer", "Glastür (Haupteingang)", "Fenster und Türen", "wand", 1200, (-1.05, -0.14, 0.0, 1.05, 0.0, 2.45), 0.03),
    _m("notausgang_schild", "Notausgang-Schild", "Fenster und Türen", "wand", 1200, (-0.30, -0.05, 2.325, 0.30, 0.0, 2.475), 0.005),
    _m("notausgang_haengend", "Notausgang-Schild (hängend)", "Fenster und Türen", "decke", 1200,
       (-0.30, -0.025, 2.425, 0.30, 0.025, 3.0), 0.01),
    # --- Flur ----------------------------------------------------------------------------
    _m("bank", "Flurbank", "Flur", "frei", 1200, (-0.80, -0.20, 0.0, 0.80, 0.20, 0.46), 0.02),
    _m("garderobe", "Garderobe", "Flur", "wand", 1200, (-0.90, -0.12, 1.55, 0.90, 0.0, 1.65), 0.005),
    _m("jacke", "Jacke", "Flur", "wand", 1200, (-0.20, -0.15, 0.97, 0.20, 0.0, 1.62), 0.06),
    _m("pinnwand", "Pinnwand", "Flur", "wand", 1200, (-0.80, -0.03, 1.05, 0.80, 0.0, 2.00), 0.01),
    _m("feuerloescher", "Feuerlöscher", "Flur", "wand", 1200, (-0.13, -0.21, 0.30, 0.13, 0.0, 0.92), 0.05),
    _m("muelleimer", "Mülleimer", "Flur", "frei", 1200, (-0.16, -0.16, 0.0, 0.16, 0.16, 0.40), 0.01),
    # --- Klassenzimmer ---------------------------------------------------------------
    _m("lehrerpult", "Lehrerpult", "Klassenzimmer", "frei", 1200, (-0.70, -0.375, 0.0, 0.70, 0.375, 0.76), 0.02),
    _m("wanduhr", "Wanduhr", "Klassenzimmer", "wand", 1200, (-0.19, -0.06, 2.27, 0.19, 0.0, 2.65), 0.01),
    _m("schrank", "Klassenschrank", "Klassenzimmer", "frei", 1200, (-1.0, -0.25, 0.0, 1.0, 0.25, 1.09), 0.02),
    # --- Fachräume -------------------------------------------------------------------
    _m("laborbank", "Laborbank (Bio)", "Fachräume", "frei", 1200, (-1.30, -0.40, 0.0, 1.30, 0.40, N), 0.02),
    _m("hocker", "Laborhocker", "Fachräume", "frei", 1200, (-0.17, -0.17, 0.0, 0.17, 0.17, 0.62), 0.02),
    _m("skelett", "Skelett", "Fachräume", "frei", 1500, (-0.30, -0.25, 0.0, 0.30, 0.25, 1.85), 0.08),
    _m("aquarium", "Aquarium", "Fachräume", "frei", 1200, (-1.0, -0.29, 0.0, 1.0, 0.29, N), 0.02),
    _m("monitor", "Monitor", "Fachräume", "frei", 1200, (-0.24, N, 0.0, 0.24, N, N), 0.01),
    _m("tastatur", "Tastatur", "Fachräume", "frei", 1200, (-0.20, -0.08, 0.0, 0.20, 0.08, 0.02), 0.01),
    _m("pc", "PC", "Fachräume", "frei", 1200, (-0.10, -0.22, 0.0, 0.10, 0.22, 0.45), 0.01),
    _m("serverschrank", "Serverschrank", "Fachräume", "frei", 1200, (-0.40, -0.425, 0.0, 0.40, 0.425, 2.0), 0.02),
    _m("tisch_gross", "Konferenztisch-Modul", "Fachräume", "frei", 1200, (-1.0, -0.50, 0.0, 1.0, 0.50, 0.76), 0.01),
    _m("kaffeemaschine", "Kaffeemaschine", "Fachräume", "frei", 1200, (-0.175, -0.21, 0.0, 0.175, 0.21, 0.45), 0.02),
    # Arbeitsplatte auf 0,90 wie bei der Laborbank; die Armatur ragt darüber
    _m("theke", "Küchenzeile", "Fachräume", "frei", 1200, (-1.0, -0.30, 0.0, 1.0, 0.30, N), 0.03),
    _m("postfaecher", "Lehrer-Postfächer", "Fachräume", "wand", 1200, (-1.0, -0.35, 1.0, 1.0, 0.0, 1.90), 0.01),
    # --- Mensa -----------------------------------------------------------------------
    _m("mensa_tisch", "Mensatisch", "Mensa", "frei", 1200, (-1.20, -0.40, 0.0, 1.20, 0.40, 0.76), 0.01),
    _m("mensa_bank", "Mensabank", "Mensa", "frei", 1200, (-1.15, -0.15, 0.0, 1.15, 0.15, 0.46), 0.01),
    _m("essensausgabe", "Essensausgabe", "Mensa", "frei", 1200, (-1.0, -0.35, 0.0, 1.0, 0.35, N), 0.03),
    _m("getraenkeautomat", "Getränkeautomat", "Mensa", "frei", 1200, (-0.45, -0.40, 0.0, 0.45, 0.40, 1.85), 0.02),
    _m("tablett", "Tablett", "Mensa", "frei", 1200, (-0.20, -0.14, 0.0, 0.20, 0.14, 0.02), 0.005),
    # --- Bibliothek ------------------------------------------------------------------
    _m("buecherregal", "Bücherregal", "Bibliothek", "frei", 500, (-0.50, -0.22, 0.0, 0.50, 0.22, 1.95), 0.01),
    _m("lesetisch", "Lesetisch", "Bibliothek", "frei", 1200, (-0.90, -0.40, 0.0, 0.90, 0.40, 0.76), 0.01),
    # --- WC ----------------------------------------------------------------------------
    _m("kabine", "WC-Kabine", "WC", "frei", 1200, (-0.525, -0.725, 0.0, 0.525, 0.725, 2.05), 0.01),
    _m("kabinen_tuer", "Kabinentür", "WC", "scharnier", 1200, (0.0, -0.03, 0.0, 0.95, 0.05, 1.85), 0.03),
    _m("toilette", "Toilette", "WC", "frei", 1200, (-0.20, -0.275, 0.0, 0.20, 0.275, 0.82), 0.02),
    _m("waschbecken", "Waschbecken", "WC", "wand", 1200, (-0.25, -0.45, N, 0.25, 0.0, N), 0.01),
    _m("spiegel", "Spiegel", "WC", "wand", 1200, (-0.275, -0.01, 1.15, 0.275, 0.0, 1.85), 0.003),
    _m("handtuchspender", "Handtuchspender", "WC", "wand", 1200, (-0.15, -0.12, 1.10, 0.15, 0.0, 1.50), 0.005),
    # --- Lager und Hausmeister -------------------------------------------------------
    _m("regal_metall", "Schwerlastregal", "Lager", "frei", 1200, (-0.60, -0.25, 0.0, 0.60, 0.25, 2.0), 0.01),
    _m("karton_s", "Karton klein", "Lager", "frei", 1200, (-0.15, -0.125, 0.0, 0.15, 0.125, 0.22), 0.005),
    _m("karton_m", "Karton mittel", "Lager", "frei", 1200, (-0.225, -0.175, 0.0, 0.225, 0.175, 0.30), 0.005),
    _m("karton_l", "Karton groß", "Lager", "frei", 1200, (-0.30, -0.20, 0.0, 0.30, 0.20, 0.40), 0.005),
    _m("werkbank", "Werkbank", "Lager", "frei", 1200, (-1.10, -0.35, 0.0, 1.10, 0.35, N), 0.05),
    _m("werkzeugkasten", "Werkzeugkasten", "Lager", "frei", 1200, (-0.25, -0.125, 0.0, 0.25, 0.125, 0.22), 0.01),
    _m("farbeimer", "Farbeimer", "Lager", "frei", 1200, (-0.10, -0.10, 0.0, 0.10, 0.10, 0.22), 0.02),
    _m("putzeimer", "Putzeimer mit Mopp", "Lager", "frei", 1200, (-0.20, -0.20, 0.0, 0.20, 0.20, 1.40), 0.08),
]

SPEZ = dict(_LISTE)
REIHENFOLGE = [mid for mid, _ in _LISTE]

BLOECKE = ["Fenster und Türen", "Flur", "Klassenzimmer", "Fachräume", "Mensa", "Bibliothek",
           "WC", "Lager", "Verlorene Sachen"]

# Die zehn wichtigsten (Reihenfolge aus der Vorgabe)
WICHTIG = REIHENFOLGE[:10]
VERLOREN = [m for m in REIHENFOLGE if SPEZ[m]["block"] == "Verlorene Sachen"]

assert len(SPEZ) == len(_LISTE), "doppelte id"
