import os, requests, json
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv("RINGBA_API_KEY")
ACCOUNT_ID = os.getenv("RINGBA_ACCOUNT_ID")
url = "https://api.ringba.com/v2/call-logs"
headers = {"Authorization": f"Token {API_KEY}", "Content-Type": "application/json"}

body = {
  "accountId": ACCOUNT_ID,
  "reportStart": "2025-07-20T00:00:00Z",
  "reportEnd": "2025-07-23T23:59:59Z"
}

resp = requests.post(url, headers=headers, json=body)
print(resp.status_code)
try:
  data = resp.json()
  calls = data.get("callLog", {}).get("data", [])
  print(f"Found {len(calls)} records")
  # inspect first few records
  print(json.dumps(calls[:2], indent=2))
except Exception as e:
  print("Error parsing JSON:", e, "raw:", resp.text[:200])
