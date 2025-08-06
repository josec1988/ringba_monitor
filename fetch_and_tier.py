#!/usr/bin/env python3
import os
import csv
import datetime
import requests
from io import StringIO
from dotenv import load_dotenv

# 1) Load creds from .env
load_dotenv()
RINGBA_API_KEY    = os.getenv("RINGBA_API_KEY")
RINGBA_EXPORT_URL = os.getenv("RINGBA_EXPORT_URL")   # set this to your export URL
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
if not RINGBA_API_KEY or not RINGBA_EXPORT_URL or not SLACK_WEBHOOK_URL:
    raise RuntimeError("Missing RINGBA_API_KEY, RINGBA_EXPORT_URL or SLACK_WEBHOOK_URL in .env")

# 2) Compute last-full-hour in UTC
now = datetime.datetime.now(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
start = (now - datetime.timedelta(hours=1)).isoformat().replace("+00:00", "Z")
end   =  now.isoformat().replace("+00:00", "Z")

# 3) Fetch the CSV export
#    We pass start/end as query params on the export URL
params = {"startDate": start, "endDate": end}
headers = {
    "Authorization": f"Bearer {RINGBA_API_KEY}",
    "Accept": "text/csv"
}
resp = requests.get(RINGBA_EXPORT_URL, headers=headers, params=params)
resp.raise_for_status()

# 4) Read CSV into memory
csv_text = resp.text
reader = csv.DictReader(StringIO(csv_text))

# 5) Process & tier
tiered = []
for row in reader:
    if row.get("Status") != "Connected":
        continue
    calls   = int(row.get("Connected Calls", 0))
    revenue = float(row.get("Revenue", 0) or 0)
    rpc     = revenue / calls if calls else 0.0

    if rpc >= 20:
        tier = "Tier 1"
    elif rpc >= 10:
        tier = "Tier 2"
    else:
        tier = "Tier 3"

    tiered.append({
        "Campaign":     row.get("Campaign",""),
        "Target":       row.get("Target",""),
        "Connected":    calls,
        "Revenue":      round(revenue,2),
        "RPC":          round(rpc,2),
        "Tier":         tier
    })

# 6) Write out full CSV
out_file = "ringba_tiered.csv"
if tiered:
    with open(out_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(tiered[0].keys()))
        writer.writeheader()
        writer.writerows(tiered)

# 7) Slack preview of top 5
preview_lines = [
    f"{r['Campaign']} | {r['Target']} | RPC ${r['RPC']} | {r['Tier']}"
    for r in tiered[:5]
]
text = f"*Ringba Tier Report* ({start}–{end})\n" + "\n".join(preview_lines)
slack_resp = requests.post(SLACK_WEBHOOK_URL, json={"text": text})
if not slack_resp.ok:
    print("Slack post failed:", slack_resp.status_code, slack_resp.text)
    slack_resp.raise_for_status()
