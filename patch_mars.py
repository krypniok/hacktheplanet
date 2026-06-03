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

# --- 2. MULTI-RESSOURCEN PATCHER + 100% QUALITÄT ---
dateien = [f for f in os.listdir(ziel_ordner) if f.endswith(".dpst") or f.endswith(".dbst")]
if not dateien:
    print(f"fehler: keine ressourcendatei im ordner '{ordner}' gefunden!")
    sys.exit(1)

interne_menge = ui_wert * 100
b4 = (interne_menge & 0xff)
b3 = ((interne_menge >> 8) & 0xff)
b2 = ((interne_menge >> 16) & 0xff)
b1 = ((interne_menge >> 24) & 0xff)

# die bekannten alten dichte-flags, nach denen wir suchen
bekannte_flags = [
    b"\x33\x33\x33\x3f",  # erz (0.7)
    b"\x00\x00\x40\x3f",  # wasser (0.5)
    b"\x66\x66\x66\x3f"   # schwefel (0.9)
]

for datei_name in dateien:
    path = os.path.join(ziel_ordner, datei_name)
    print(f"[radar_booster] -> infiltriere und maximiere qualität in: {path}")

    with open(path, "rb") as f:
        data = bytearray(f.read())

    echte_namen = [
        b"IronOre", b"CopperOre", b"IronSulfideOre", 
        b"AluminiumOre", b"NickelOre", b"PotassiumChloride", 
        b"Silica", b"Sulfur", b"UraniumOre", b"Water"
    ]

    for name in echte_namen:
        for m in re.finditer(re.escape(name), data):
            start = m.end()
            
            for offset in range(20):
                pos = start + offset
                if pos + 8 <= len(data):
                    vier_bytes = bytes(data[pos:pos+4])
                    if vier_bytes in bekannte_flags:
                        # 1. QUALITÄT AUF 100% REINHEIT PUSHEN (float 1.0 = 00 00 80 3f)
                        data[pos]   = 0x00
                        data[pos+1] = 0x00
                        data[pos+2] = 0x80
                        data[pos+3] = 0x3f
                        
                        # 2. MENGE DIREKT DAHINTER INJEKTIEREN
                        data[pos+4] = b4
                        data[pos+5] = b3
                        data[pos+6] = b2
                        data[pos+7] = b1
                        break

    with open(path, "wb") as f:
        f.write(data)

print(f"\n[global_scan_erfolgreich] -> alles auf 5000 einheiten und exakt 100% qualität gepeitscht!")
