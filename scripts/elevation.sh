#!/usr/bin/env bash
# Snijdt hoogtepakketten (PMTiles, Terrarium-hoogtetegels) per provincie uit Mapterhorn.
# Gebruik: elevation.sh <pmtiles-programma> <uitvoermap> [regio-id ...]
# Zonder regio-id's worden alle provincies uit regions.json gemaakt (niet heel Nederland:
# dat bestand is te groot om als overzicht aan te bieden).
set -euo pipefail

pm="$1"; out="$2"; shift 2
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"

src="https://download.mapterhorn.com/planet.pmtiles"
maxzoom=12
curl -sfI "$src" >/dev/null || { echo "Mapterhorn niet bereikbaar" >&2; exit 1; }
echo "Bron: $src (tot zoom $maxzoom)"

# Het plan komt op Windows met regeleinde CR LF; die CR hoort niet bij de waarde.
python3 -I "$here/maps_plan.py" "$here/../regions.json" "$@" | while IFS=$'\t\r' read -r id _ west south east north; do
  [ "$id" = "nl" ] && continue
  echo "== $id"
  "$pm" extract "$src" "$out/$id.pmtiles" \
    --bbox="$west,$south,$east,$north" --maxzoom="$maxzoom" </dev/null >/dev/null 2>&1
done

python3 -I "$here/elevation_manifest.py" "$src" "$maxzoom" "$here/../regions.json" "$out"
