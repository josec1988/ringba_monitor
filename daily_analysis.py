import pandas as pd
from datetime import date, timedelta

# ─ Config ──────────────────────────────────────
TODAY_FILE   = 'buyer-daily-report.csv'
HIST_FILE    = 'historical_aggregates.csv'
OUT_REPORT   = 'daily_buyer_reports.txt'
OUT_ISSUES   = 'daily_buyer_issues.txt'
TODAY        = date.today() - timedelta(days=1)

# ─ Load & Validate Today’s Data ─────────────────
df = pd.read_csv(TODAY_FILE)
required = {'Target','Incoming','Converted','Duplicate','Revenue'}
missing  = required - set(df.columns)
if missing:
    raise RuntimeError(f"Missing columns: {missing}")

# ─ Aggregate Today’s Snapshot ────────────────────
snap = (
    df
    .groupby(['Target'], as_index=False)
    .agg({
        'Incoming':'sum',
        'Converted':'sum',
        'Duplicate':'sum',
        'Revenue':'sum'
    })
    .rename(columns={'Incoming':'Raw_Calls','Duplicate':'Duplicates'})
)
snap['RPC'] = snap['Revenue'] / snap['Raw_Calls'].replace(0, pd.NA)

# ─ Load Baseline (per-day averages) ──────────────
hist = pd.read_csv(HIST_FILE, parse_dates=['Date'])
baseline = hist.rename(columns={
    'Raw_Calls':'Raw_Calls_avg',
    'Converted':'Converted_avg',
    'Revenue':'Revenue_avg',
    'Duplicates':'Duplicates_avg'
})[['Target','Raw_Calls_avg','Converted_avg','Revenue_avg','Duplicates_avg']]

# ─ Merge & Flag Anomalies ────────────────────────
report = snap.merge(baseline, on='Target', how='left')
issues = []

for _, r in report.iterrows():
    # High duplicates
    if r.Duplicates / r.Raw_Calls > 0.20:
        issues.append((r.Target, 'High Duplicates'))

    # Revenue drop/spike vs per-day avg
    if pd.notna(r.Revenue_avg) and r.Revenue_avg > 0:
        pct = (r.Revenue - r.Revenue_avg) / r.Revenue_avg
        if pct < -0.25:
            issues.append((r.Target, 'Revenue Drop >25%'))
        elif pct > 0.50:
            issues.append((r.Target, 'Revenue Spike >50%'))

    # Conversion rate shift vs per-day avg
    if r.Raw_Calls_avg and r.Raw_Calls:
        base_rate  = r.Converted_avg / r.Raw_Calls_avg
        today_rate = r.Converted     / r.Raw_Calls
        if abs(today_rate - base_rate) > 0.05:
            issues.append((r.Target, 'Conv Rate Shift >5pp'))

# ─ Write Full Report ────────────────────────────
with open(OUT_REPORT, 'w') as f:
    for _, r in report.iterrows():
        f.write(f"Daily Performance Report – {r.Target}\n")
        f.write(f"Date: {TODAY}\n")
        f.write(f"Raw Calls: {int(r.Raw_Calls)}\n")
        f.write(f"Converted Calls: {int(r.Converted)}\n")
        f.write(f"Sales (Revenue): ${r.Revenue:.2f}\n")
        f.write(f"RPC: ${r.RPC:.2f}\n")
        f.write(f"Duplicates: {int(r.Duplicates)}\n\n")

# ─ Write Issues List ────────────────────────────
with open(OUT_ISSUES, 'w') as f:
    for target, issue in issues:
        f.write(f"{target} : {issue}\n")

# ─ Append Today to History ───────────────────────
to_append = snap[['Target','Raw_Calls','Converted','Revenue','Duplicates']].copy()
to_append['Date'] = TODAY
to_append.to_csv(HIST_FILE, mode='a', header=False, index=False)
