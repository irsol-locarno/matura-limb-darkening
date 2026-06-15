#!/usr/bin/env python3
import json
from pathlib import Path
from collections import defaultdict

center_dir = Path("/data/mdata/projects/matura_projects/limb_darkening_2026/data/legacy_raw/center")
limb_dir = Path("/data/mdata/projects/matura_projects/limb_darkening_2026/data/legacy_raw/limb")

wavelengths = defaultdict(lambda: {"center": [], "limb": []})

for center_file in sorted(center_dir.glob("*.dat")):
    parts = center_file.stem.split("_")
    wavelength = parts[0]
    wavelengths[wavelength]["center"].append(center_file.name)

for limb_file in sorted(limb_dir.glob("*.dat")):
    parts = limb_file.stem.split("_")
    wavelength = parts[0]
    wavelengths[wavelength]["limb"].append(limb_file.name)

valid_wavelengths = {}
for wavelength, files in sorted(wavelengths.items()):
    if len(files["center"]) == 5 and len(files["limb"]) == 9:
        valid_wavelengths[wavelength] = {
            "center": sorted(files["center"]),
            "limb": sorted(files["limb"])
        }
    else:
        print(f"Excluding {wavelength}: center={len(files['center'])}, limb={len(files['limb'])}")

config = {
    "data_dir": "/data/mdata/projects/matura_projects/limb_darkening_2026/data/legacy_raw",
    "wavelengths": valid_wavelengths,
    "mu_values": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
    "center_sequence": ["c1", "c2", "c3", "c4", "c5"]
}

output_path = Path(__file__).parent / "wavelength_config.json"
with open(output_path, "w") as f:
    json.dump(config, f, indent=2)

print(f"Config written to {output_path}")
print(f"Valid wavelengths: {len(valid_wavelengths)}")
print(f"Wavelengths: {', '.join(sorted(valid_wavelengths.keys()))}")
