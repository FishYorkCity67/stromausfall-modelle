# Stromausfall – 3D-Modelle

Low-Poly-Modelle für das Browser-Spiel „Stromausfall“ auf Erik Byte: eine deutsche Schule im Dunkeln,
die man mit der Taschenlampe durchsucht. Alle Modelle sind mit Blender-Python (bmesh) von Grund auf
gebaut, ohne fremde oder KI-erzeugte Meshes und ohne Bildtexturen. Die Farbe steckt im Material,
die kleinen Fasen an den Kanten sorgen im Lichtkegel für Glanzkanten.

Für das Spiel reicht eine Datei:

```
https://raw.githubusercontent.com/FishYorkCity67/stromausfall-modelle/main/models.json
```

## Dateien

| Pfad | Inhalt |
|---|---|
| `models.json` | alle Modelle in einer Datei (höchstens 2,5 MB) |
| `models/<id>.json` | jedes Modell einzeln, gleicher Aufbau wie ein Eintrag in `models.json` |
| `glb/<id>.glb` | dieselben Modelle als glTF-Binärdatei zum Ansehen (glTF-üblich mit Y oben) |
| `previews/<id>.png` | Vorschaubilder 512 × 512 (Eevee, Taschenlampen-Licht) |
| `blender/stromausfall_modelle.blend` | Blender-Datei, jedes Modell in einer eigenen Collection mit dem Namen der id |
| `scripts/` | Bau-, Export- und Prüfskripte (siehe unten) |

## Format

### Achsen und Einheiten

- Alle Koordinaten in den JSON-Dateien sind **Blender-Achsen**: X nach rechts, Y nach hinten, **Z nach oben**,
  der Boden ist Z = 0. Das Spiel rechnet selbst um: Spiel (x, y, z) = Blender (x, z, −y).
- 1 Blender-Einheit = 1 m. In `pos` stehen **Millimeter** als ganze Zahlen (1000 = 1 m).

### Ursprung und Ausrichtung (`art`)

| `art` | Ursprung | Ausrichtung |
|---|---|---|
| `frei` | auf dem Boden, in der Mitte der Grundfläche | Vorderseite zeigt nach −Y. Am Schülertisch sitzt man auf der −Y-Seite, die Stuhllehne ist bei +Y. |
| `wand` | Z = 0, mittig in X, auf der Wandebene Y = 0 | Das Ding liegt bei Y < 0, die Rückseite genau auf Y = 0. Es gibt keine Fläche, die in die Wand (+Y) zeigt. |
| `zarge` | wie `wand` | Die Türzarge sitzt mittig auf der Wandebene (Y −0,07 … +0,07). |
| `scharnier` | am Scharnier, unten | Bewegliche Teile (Türblatt, Spindtür, Kabinentür). Geschlossen läuft das Blatt von dort entlang +X; zum Öffnen um die senkrechte Achse durch den Ursprung drehen. |
| `decke` | auf dem Boden unter dem Ding | Die Oberkante liegt auf Z = 3,0 (Deckenhöhe 3 m). |

### Aufbau von `models.json`

```json
{"version":1,"spiel":"stromausfall","models":{
"stuhl":{"id":"stuhl","name":"Schulstuhl","groesse":[0.42,0.464,0.862],"dreiecke":264,"art":"frei",
         "box":[-210,-232,0,210,232,862],"teile":[{"mat":"plastik","farbe":"#e07b39","emit":0.0,
         "pos":[…],"nor":[…],"uv":[…],"idx":[…]}, …]},
…}}
```

Pro Modell:

| Feld | Bedeutung |
|---|---|
| `id`, `name` | Kennung und deutscher Anzeigename |
| `groesse` | `[B, T, H]` in Metern = Ausdehnung in X, Y, Z |
| `dreiecke` | Anzahl der Dreiecke |
| `art` | siehe Tabelle oben (zusätzliches Feld) |
| `box` | `[x0, y0, z0, x1, y1, z1]` in mm (zusätzliches Feld) |
| `punkte` | nur bei manchen Modellen: Andockpunkte in mm, z. B. bei `tuer_zarge` der Punkt `tuer_blatt` (dort sitzt der Ursprung des Türblatts) und bei `spind` der Punkt `spind_tuer` |
| `teile` | ein Eintrag pro Material (höchstens 6) |

Pro Teil:

| Feld | Bedeutung |
|---|---|
| `mat` | einer der 12 Materialnamen unten |
| `farbe` | Grundfarbe `#rrggbb` (sRGB) |
| `emit` | Leuchtstärke 0 … 2; nur bei `leuchtend` größer 0 (die Deckenlampe hat 0, weil sie erst leuchtet, wenn der Strom zurückkommt) |
| `pos` | `x, y, z, x, y, z, …` in mm |
| `nor` | Normale pro Ecke, `nx, ny, nz, …` als −127 … 127. Glatte und flache Schattierung ist darin schon enthalten. |
| `uv` | `u, v, …` mal 1000 |
| `idx` | je drei Indizes ein Dreieck, von außen gesehen gegen den Uhrzeigersinn |

Pro Teil gibt es höchstens 65.000 Ecken, die Indizes passen also in ein `Uint16Array`.

### Materialien

| Name | UV |
|---|---|
| `holz`, `metall`, `lack`, `plastik`, `keramik`, `chrom`, `stoff` | in Metern (Box-Projektion): 1000 = 1 m |
| `glas`, `leuchtend`, `tafel`, `schild` | 0 … 1 über die ganze Fläche |
| `buecher` | u in Metern, v 0 … 1 über 0,32 m Höhe |

In der Blender-Datei heißen die Materialien `name.variante` (z. B. `metall.anthrazit`); exportiert wird
nur der Teil vor dem Punkt.

## Modelle

<!-- MODELLE -->
21 von 68 Modellen, zusammen 5.734 Dreiecke, `models.json` 0,29 MB.

### Fenster und Türen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fenster.png" width="128" alt="Fenstermodul"> | **Fenstermodul**<br>`fenster` | 402 / 900 | 2,50 × 0,24 × 1,70 | glas, lack, metall, plastik |
| <img src="previews/tuer_zarge.png" width="128" alt="Stahlzarge"> | **Stahlzarge**<br>`tuer_zarge` | 72 / 200 | 1,24 × 0,14 × 2,22 | lack, plastik |
| <img src="previews/tuer_blatt.png" width="128" alt="Klassenzimmertür"> | **Klassenzimmertür**<br>`tuer_blatt` | 288 / 300 | 1,05 × 0,19 × 2,12 | chrom, glas, holz, metall, plastik |
| <img src="previews/deckenlampe.png" width="128" alt="Rasterleuchte"> | **Rasterleuchte**<br>`deckenlampe` | 98 / 120 | 1,29 × 0,29 × 0,09 | leuchtend, metall |
| <img src="previews/heizkoerper.png" width="128" alt="Heizkörper"> | **Heizkörper**<br>`heizkoerper` | 357 / 400 | 1,70 × 0,10 × 0,51 | chrom, metall, plastik |

### Flur

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/spind.png" width="128" alt="Spind"> | **Spind**<br>`spind` | 166 / 260 | 0,50 × 0,42 × 1,86 | chrom, metall |
| <img src="previews/spind_tuer.png" width="128" alt="Spindtür"> | **Spindtür**<br>`spind_tuer` | 114 / 120 | 0,48 × 0,04 × 1,76 | lack, metall, plastik, schild |

### Klassenzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/schueler_tisch.png" width="128" alt="Schülertisch"> | **Schülertisch**<br>`schueler_tisch` | 224 / 260 | 1,30 × 0,60 × 0,75 | holz, metall, plastik |
| <img src="previews/stuhl.png" width="128" alt="Schulstuhl"> | **Schulstuhl**<br>`stuhl` | 264 / 300 | 0,42 × 0,46 × 0,86 | metall, plastik |
| <img src="previews/tafel.png" width="128" alt="Tafel"> | **Tafel**<br>`tafel` | 198 / 1200 | 4,00 × 0,12 × 1,32 | metall, stoff, tafel |

### Verlorene Sachen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/handy.png" width="128" alt="Handy"> | **Handy**<br>`handy` | 240 / 400 | 0,082 × 0,160 × 0,012 | leuchtend, plastik |
| <img src="previews/schluessel.png" width="128" alt="Schlüsselbund"> | **Schlüsselbund**<br>`schluessel` | 388 / 400 | 0,173 × 0,081 × 0,006 | chrom, metall, plastik, schild |
| <img src="previews/federmaeppchen.png" width="128" alt="Federmäppchen"> | **Federmäppchen**<br>`federmaeppchen` | 247 / 400 | 0,241 × 0,080 × 0,085 | holz, lack, metall, plastik, stoff |
| <img src="previews/turnbeutel.png" width="128" alt="Turnbeutel"> | **Turnbeutel**<br>`turnbeutel` | 344 / 400 | 0,36 × 0,43 × 0,05 | plastik, stoff |
| <img src="previews/taschenrechner.png" width="128" alt="Taschenrechner"> | **Taschenrechner**<br>`taschenrechner` | 388 / 400 | 0,090 × 0,160 × 0,020 | leuchtend, plastik |
| <img src="previews/brille.png" width="128" alt="Brille"> | **Brille**<br>`brille` | 340 / 400 | 0,128 × 0,027 × 0,044 | chrom, lack, plastik |
| <img src="previews/trinkflasche.png" width="128" alt="Trinkflasche"> | **Trinkflasche**<br>`trinkflasche` | 348 / 400 | 0,068 × 0,068 × 0,235 | lack, plastik |
| <img src="previews/kopfhoerer.png" width="128" alt="Kopfhörer"> | **Kopfhörer**<br>`kopfhoerer` | 324 / 400 | 0,200 × 0,084 × 0,168 | metall, plastik, stoff |
| <img src="previews/cap.png" width="128" alt="Kappe"> | **Kappe**<br>`cap` | 332 / 400 | 0,188 × 0,287 × 0,112 | stoff |
| <img src="previews/ball.png" width="128" alt="Fußball"> | **Fußball**<br>`ball` | 360 / 400 | 0,216 × 0,220 × 0,220 | plastik |
| <img src="previews/batterie.png" width="128" alt="Batterie (Typ D)"> | **Batterie (Typ D)**<br>`batterie` | 240 / 400 | 0,100 × 0,046 × 0,045 | chrom, lack, metall |

Noch nicht fertig (47): `tuer_schild`, `stahltuer`, `glastuer`, `notausgang_schild`, `notausgang_haengend`, `bank`, `garderobe`, `jacke`, `pinnwand`, `feuerloescher`, `muelleimer`, `lehrerpult`, `wanduhr`, `schrank`, `laborbank`, `hocker`, `skelett`, `aquarium`, `monitor`, `tastatur`, `pc`, `serverschrank`, `tisch_gross`, `kaffeemaschine`, `theke`, `postfaecher`, `mensa_tisch`, `mensa_bank`, `essensausgabe`, `getraenkeautomat`, `tablett`, `buecherregal`, `lesetisch`, `kabine`, `kabinen_tuer`, `toilette`, `waschbecken`, `spiegel`, `handtuchspender`, `regal_metall`, `karton_s`, `karton_m`, `karton_l`, `werkbank`, `werkzeugkasten`, `farbeimer`, `putzeimer`
<!-- /MODELLE -->

## Skripte

Gebaut und geprüft mit Blender 5.2.

| Skript | Aufgabe |
|---|---|
| `scripts/spez.py` | Vorgaben pro Modell: Name, Block, `art`, Dreiecksgrenze, erwartete Maße |
| `scripts/bau.py` | Baukasten: Quader mit Fase, Profile entlang Pfaden, Drehkörper, UVs, Materialien |
| `scripts/modelle_*.py` | die Modelle, ein Bauplan pro id |
| `scripts/build_models.py` | baut die Modelle in Blender in ihre Collections |
| `scripts/export_models.py` | schreibt `models.json`, `models/`, `glb/` und `previews/` |
| `scripts/check_models.py` | prüft `models.json` ohne Blender (Format, Grenzen, Maße, Ausrichtung) |
| `scripts/pruefbilder.py` | Kontrollbilder beim Bauen: Nachbau aus `models.json`, Ansicht von hinten, Türen an ihren Andockpunkten |
| `scripts/readme.py` | schreibt die Modellliste in diese README |

```
blender -b blender/stromausfall_modelle.blend --python scripts/build_models.py -- --speichern
blender -b blender/stromausfall_modelle.blend --python scripts/export_models.py
python scripts/check_models.py
python scripts/readme.py
```

Gebaut mit Blender + Claude Code.
