#!/usr/bin/env python3
import sys
import re
import os
import struct

if len(sys.argv) < 4:
    print("fehler! nutzung: python3 patch_mars.py <ordnername> <menge> <qualität_0_100>")
    print("beispiel:       python3 patch_mars.py Fleischeinlage4 5000 85")
    sys.exit(1)

ordner = sys.argv[1]
try:
    ui_wert = int(sys.argv[2])
    ui_quali = int(sys.argv[3])
except ValueError:
    print("fehler: menge und qualität müssen ganzzahlen sein!")
    sys.exit(1)

if not (0 <= ui_quali <= 100):
    print("fehler: qualität muss zwischen 0 und 100 liegen!")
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

# --- 2. REINER BYTE-GENERATOR ---
interne_menge = ui_wert * 100
b4 = (interne_menge & 0xff)
b3 = ((interne_menge >> 8) & 0xff)
b2 = ((interne_menge >> 16) & 0xff)
b1 = ((interne_menge >> 24) & 0xff)

# absolut saubere float-konvertierung für die reinheit
float_quali = float(ui_quali) / 100.0
q_bytes = struct.pack("<f", float_quali)

# wir fügen das neue 100%-flag (00 00 80 3f) mit in die suchliste ein, 
# falls du das skript zweimal hintereinander auf denselben spielstand anwendest!
bekannte_flags = [
    b"\x33\x33\x33\x3f",  # erz (0.7)
    b"\x00\x00\x40\x3f",  # wasser (0.5)
    b"\x66\x66\x66\x3f",  # schwefel (0.9)
    b"\x00\x00\x80\x3f"   # bereits gepatchtes max-flag (1.0)
]

dateien = [f for f in os.listdir(ziel_ordner) if f.endswith(".dpst") or f.endswith(".dbst")]
if not dateien:
    print(f"fehler: keine ressourcendatei im ordner '{ordner}' gefunden!")
    sys.exit(1)

for datei_name in dateien:
    path = os.path.join(ziel_ordner, datei_name)
    print(f"[radar_booster] -> infiltriere ressourcen (menge: {ui_wert}, quali: {ui_quali}%) in: {path}")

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
                        # 1. QUALITÄT REINZWINGEN
                        data[pos]   = q_bytes[0]
                        data[pos+1] = q_bytes[1]
                        data[pos+2] = q_bytes[2]
                        data[pos+3] = q_bytes[3]
                        
                        # 2. MENGE REINZWINGEN
                        data[pos+4] = b4
                        data[pos+5] = b3
                        data[pos+6] = b2
                        data[pos+7] = b1
                        break

    with open(path, "wb") as f:
        f.write(data)

print(f"\n[global_scan_erfolgreich] -> qualität überschrieben mit hex: {q_bytes.hex()}!")
