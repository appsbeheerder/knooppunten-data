"""Maakt elevation-manifest.json voor de hoogtebestanden in een map."""
import datetime
import hashlib
import json
import os
import sys

src, maxzoom, regions_path, out = sys.argv[1:5]
regions = json.load(open(regions_path, encoding="utf-8"))["regions"]
files = []
for r in regions:
    path = os.path.join(out, r["id"] + ".pmtiles")
    if not os.path.exists(path):
        continue
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    files.append({
        "id": r["id"],
        "name": r["name"],
        "file": r["id"] + ".pmtiles",
        "size": os.path.getsize(path),
        "sha256": h.hexdigest(),
        "bbox": r["bbox"],
        "maxZoom": int(maxzoom),
    })
manifest = {
    "version": 1,
    "source": src,
    "builtOn": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
    "encoding": "terrarium",
    "tileSize": 512,
    "license": "Hoogtegegevens: Mapterhorn. Nederland: AHN.nl (CC BY 4.0); elders o.a. Copernicus "
               "(produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence "
               "and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA). "
               "Volledige lijst: https://mapterhorn.com/attribution",
    "elevation": files,
}
with open(os.path.join(out, "elevation-manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
    f.write("\n")
print("%d hoogtepakketten, %d bytes" % (len(files), sum(x["size"] for x in files)))
