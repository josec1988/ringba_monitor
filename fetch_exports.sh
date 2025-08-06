#!/usr/bin/env bash
# pulls the two export CSVs from the Razer (over Tailscale)

# Razer (Windows) details
RAZER_USER="corea"
RAZER_HOST="100.89.47.50"  # your Razer’s Tailscale IP
RAZER_SRC="C:/Users/corea/Downloads"

# Local destination directory
DEST_DIR="$HOME/standard-conversions/projects/ringba_monitor"
FILES=("initial-7day-buyer.csv" "buyer-daily-report.csv")

for f in "${FILES[@]}"; do
  SRC="${RAZER_USER}@${RAZER_HOST}:${RAZER_SRC}/${f}"
  DST="${DEST_DIR}/${f}"
  echo "DEBUG: Fetching $SRC → $DST"
  scp -v -o ConnectTimeout=10 "$SRC" "$DST"
done
