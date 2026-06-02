#!/usr/bin/env python3
import sys
import re
import os

if len(sys.argv) < 3:
    print("fehler! nutzung: python3 patch_mars.py <ordnername> <ui_wert>")
    print("beispiel:       python3 patch_mars.py Fleischeinlage4 5000")
    sys.exit(1)

ordner = sys.argv[1]
try:
    ui_wert = int(sys.argv[2])
except ValueError:
    print("fehler: der ui-wert muss eine ganzzahl sein!")
    sys.exit(1)

basis_pfad = "/media/steam_beute/SteamLibrary/steamapps/compatdata/2767480/pfx/drive_c/users/steamuser/Documents/My Games/Alien Horizon"
ziel_ordner = os.path.join(basis_pfad, ordner)

if not os.path.exists(ziel_ordner):
    print(f"fehler: ordner '{ordner}' existiert nicht!")
    sys.exit(1)

# --- 1. HEIGHTMAP FLACHWALZEN ---
hm_dateien = [f for f in os.listdir(ziel_ordner) if f.endswith(".hm")]
if hm_dateien:
    hm_path = os.path.join(ziel_ordner, hm_dateien[0])
    groesse = os.path.getsize(hm_path)
    print(f"[dd_flatten] -> walze {groesse} bytes in {hm_path} flach...")
    with open(hm_path, "r+b") as f:
        f.write(b"\x00" * groesse)

# --- 2. RESSOURCEN & SEKTOREN AUFDECKEN ---
dpst_dateien = [f for f in os.listdir(ziel_ordner) if f.endswith(".dpst")]
if not dpst_dateien:
    print(f"fehler: keine .dpst datei im ordner '{ordner}' gefunden!")
    sys.exit(1)

path = os.path.join(ziel_ordner, dpst_dateien[0])
print(f"[radar_booster] -> jage nebel des krieges in: {path}")

interne_menge = ui_wert * 100
b4 = (interne_menge & 0xff)
b3 = ((interne_menge >> 8) & 0xff)
b2 = ((interne_menge >> 16) & 0xff)
b1 = ((interne_menge >> 24) & 0xff)

with open(path, "rb") as f:
    data = bytearray(f.read())

echte_namen = [
    b"IronOre", b"CopperOre", b"IronSulfideOre", 
    b"AluminiumOre", b"NickelOre", b"PotassiumChloride", 
    b"Silica", b"Sulfur", b"UraniumOre", b"Water"
]

# wir manipulieren alle vorhandenen und decken gleichzeitig das gitter auf
for name in echte_namen:
    for m in re.finditer(re.escape(name), data):
        start = m.end()
        for offset in range(15):
            pos = start + offset
            if pos + 8 <= len(data):
                # wir brennen die sichtbarkeit (3f 80) und die menge ein
                if data[pos+3] == 0x3f or data[pos+2] == 0x3f or data[pos+3] == 0x00:
                    data[pos]   = 0x00
                    data[pos+1] = 0x00
                    data[pos+2] = 0x80
                    data[pos+3] = 0x3f  # 100% qualität / voll sichtbar
                    data[pos+4] = b4
                    data[pos+5] = b3
                    data[pos+6] = b2
                    data[pos+7] = b1
                    break

with open(path, "wb") as f:
    f.write(data)

print(f"[global_scan_erfolgreich] -> berge weg, unentdeckte adern erhellt und auf {ui_wert} fixiert!")
