import pandas as pd
from datetime import datetime, timedelta

# 1. Load the 7-day aggregate
init = pd.read_csv('initial-7day-buyer.csv')

# 2. Rename columns and compute per-day averages
init = init.rename(columns={'Incoming':'Raw_Calls','Duplicate':'Duplicates'})
for col in ['Raw_Calls','Converted','Revenue','Duplicates']:
    init[col] = init[col] / 7.0

# 3. Stamp each row with “yesterday” as its date
yesterday = (datetime.today() - timedelta(days=1)).date()
init['Date'] = yesterday

# 4. Select only the fields we need for history
hist = init[['Date','Target','Raw_Calls','Converted','Revenue','Duplicates']]

# 5. Write out the bootstrapped history file
hist.to_csv('historical_aggregates.csv', index=False)

print(f"Bootstrapped history written to historical_aggregates.csv with {len(hist)} rows.")
