# Ringba Monitor – Daily Automated Pipeline

This repository automates:

1. **Push** of Ringba CSV exports from your Windows “Razer” workstation → Linux server  
2. **Analysis** of those exports on Linux (generating per-Target performance & issues)  
3. **(Optional)** Manual fetch of the resulting reports back to Windows

---

## Overview of the Flow

| Time    | Host    | Action                                           |
| ------- | ------- | ------------------------------------------------ |
| 12:00 PM| Windows | Task Scheduler runs `push_to_server.ps1` → SCPs `initial-7day-buyer.csv` & `buyer-daily-report.csv` up to Linux over Tailscale |
| 12:05 PM| Linux   | Cron runs `daily_analysis.py` → produces `daily_buyer_reports.txt` & `daily_buyer_issues.txt` |
| (Optional) 12:10 PM | Windows | Task Scheduler could run `fetch_reports.ps1` to pull the TXT reports back to Downloads |

---

## A) Windows (Razer) Setup

1. **Install Tailscale** and **OpenSSH Client** (Optional Feature).
2. **Generate an SSH keypair** (Ed25519) in PowerShell:
   ```powershell
   ssh-keygen -t ed25519 -f $env:USERPROFILE\.ssh\id_ed25519
