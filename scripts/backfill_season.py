import subprocess
import pandas as pd
import time     

# 1. Define the range
# The 2025-26 NBA Season started on October 22, 2025.
# Let's run from the start up until yesterday.
# The 2023-24 NBA Season
start_date = "2023-10-24"
end_date = "2024-04-14"

# 2. Generate list of dates
dates = pd.date_range(start=start_date, end=end_date)

# 3. Loop and Run
for date in dates:
    date_str = date.strftime("%Y-%m-%d")
    print(f"Backfilling for {date_str}...")
    
    # This runs your other script just like you typed it in the terminal
    subprocess.run(["python", "scripts/load_nba_data.py", date_str])

    print("Sleeping for 10 seconds...") 
    time.sleep(10)

print("Backfill complete!")