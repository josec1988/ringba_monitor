import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RINGBA_API_KEY")
ACCOUNT_ID = os.getenv("ACCOUNT_ID")

url = f"https://api.ringba.com/v2/reporting/calllogs?accountId={ACCOUNT_ID}&start=2025-07-20&end=2025-07-24"
headers = {"Authorization": f"Bearer {API_KEY}"}

print(f"Fetching call logs for account {ACCOUNT_ID}...")
response = requests.get(url, headers=headers)

print("Status Code:", response.status_code)
try:
    print(response.json())
except Exception:
    print("Response text:", response.text)
