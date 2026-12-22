#!/usr/bin/env bash
# Downloads the raw Eurostat and OECD data into raw/ and converts Eurostat JSON-stat to CSV.
# Then run: python3 scripts/build_data.py raw data
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p raw
B="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
for d in sdg_05_20 earn_gr_gpgr2ag earn_gr_gpgr2 earn_gr_gpgr2ct ilc_pnp13 sdg_05_30 lfsa_eppga sdg_04_20 tqoe1c2 earn_gr_goeg; do
  curl -sf -o "raw/$d.json" "$B/$d?format=JSON&lang=EN"
  python3 scripts/jsonstat_to_csv.py "raw/$d.json" "raw/$d.csv"
done
curl -sf -H "Accept: application/vnd.sdmx.data+csv; charset=utf-8" -o raw/oecd_gwg.csv \
  "https://sdmx.oecd.org/public/rest/data/OECD.ELS.SAE,DSD_EARNINGS@GENDER_WAGE_GAP,/all?dimensionAtObservation=AllDimensions&format=csvfilewithlabels"
echo "Done. Now run: python3 scripts/build_data.py raw data"
