import os
import sys
import pandas as pd
from datetime import datetime

def compute_metrics(df):
    # Normalize column names to lowercase
    df.columns = df.columns.str.strip().str.lower()
    # Identify key columns
    duration_col = next((c for c in df.columns if 'duration' in c), None)
    buyer_col = next((c for c in df.columns if 'buyer' in c), None)
    revenue_col = next((c for c in df.columns if 'revenue' in c), None)

    if not duration_col or not buyer_col or not revenue_col:
        raise ValueError("Required columns (Duration, Buyer, Revenue) not found in CSV")

    total_calls = len(df)
    total_revenue = df[revenue_col].sum()
    rpc = total_revenue / total_calls if total_calls else 0
    converted_calls = df[df[revenue_col] > 0].shape[0]

    short_drops = df[df[duration_col] < 30].shape[0]
    short_drop_rate = short_drops / total_calls if total_calls else 0

    # Identify buyers with zero revenue but >10 calls
    buyer_stats = (
        df.groupby(buyer_col)
          .agg(calls=('revenue', 'count'), rev=('revenue', 'sum'))
          .reset_index()
    )
    zero_rev_buyers = buyer_stats[(buyer_stats['rev'] == 0) & (buyer_stats['calls'] > 10)][buyer_col].tolist()

    return {
        'total_calls': total_calls,
        'converted_calls': converted_calls,
        'total_revenue': total_revenue,
        'rpc': rpc,
        'short_drops': short_drops,
        'short_drop_rate': short_drop_rate,
        'zero_rev_buyers': zero_rev_buyers
    }

def format_slack_block(metrics, report_date, agency='', campaign=''):
    # Construct header with optional agency and campaign
    header = "Daily Performance Report"
    parts = []
    if agency:
        parts.append(agency)
    if campaign:
        parts.append(campaign)
    if parts:
        header += " – " + " - ".join(parts)

    lines = [header, f"Date: {report_date}"]
    lines.append(f"Raw Calls: {metrics['total_calls']}")
    lines.append(f"Converted Calls: {metrics['converted_calls']}")
    lines.append(f"Sales: ${metrics['total_revenue']:.2f}")
    lines.append(f"RPC: ${metrics['rpc']:.2f}")
    lines.append(f"Short Drops (<30s): {metrics['short_drops']} ({metrics['short_drop_rate']:.1%})")

    if metrics['zero_rev_buyers']:
        zr = ", ".join(metrics['zero_rev_buyers'])
        lines.append(f":warning: Zero-Rev Buyers (>10 calls): {zr}")

    return "\n".join(lines)

def main():
    # Configuration via environment variables
    report_path = os.environ.get('RINGBA_DAILY_PATH', 'buyer-daily-report.csv')
    agency = os.environ.get('AGENCY_NAME', '')
    campaign = os.environ.get('CAMPAIGN_NAME', '')

    if not os.path.exists(report_path):
        print(f"File not found: {report_path}", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(report_path)
    metrics = compute_metrics(df)
    report_date = datetime.now().strftime('%m/%d/%Y')
    slack_text = format_slack_block(metrics, report_date, agency, campaign)
    print(slack_text)

    # Optional: post to Slack if webhook is configured
    webhook = os.environ.get('SLACK_WEBHOOK_URL')
    if webhook:
        import requests
        resp = requests.post(webhook, json={"text": slack_text})
        resp.raise_for_status()

if __name__ == '__main__':
    main()
