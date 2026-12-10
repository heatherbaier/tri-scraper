import os
import requests
import csv
import re

# API endpoint
url = "https://api.rtrt.me/events/IRM-rockford703-2025/profiles"
# Credentials come from the environment so they stay out of the repo:
#   export RTRT_APPID=... RTRT_TOKEN=...
params = {
    "appid": os.environ["RTRT_APPID"],
    "token": os.environ["RTRT_TOKEN"],
    "max": 2000,
    "start": 2000
}

# Fetch data
response = requests.get(url, params=params)
data = response.json()

# Output list
parsed_data = []

for entry in data["list"]:
    race_info = entry.get("race", "")
    
    # Match 70.3 race formats like "70.3, M45-49"
    if "70.3" in race_info:
        # Extract age group
        age_group_match = re.search(r'([MF])(\d{2})-(\d{2})', race_info)
        if age_group_match:
            sex = age_group_match.group(1)
            age_min = int(age_group_match.group(2))
            age_max = int(age_group_match.group(3))
        else:
            sex = entry.get("sex", "")
            age_min = age_max = None
        
        parsed_data.append({
            "fname": entry.get("fname", ""),
            "lname": entry.get("lname", ""),
            "sex": sex,
            "race_type": "70.3",
            "age_group_min": age_min,
            "age_group_max": age_max,
            "country": entry.get("country", ""),
            "country_iso": entry.get("country_iso", ""),
            "class": entry.get("class", "")
        })

# Save to CSV
output_file = "ironman703_participants.csv"
with open(output_file, "a", newline="") as csvfile:
    fieldnames = [
        "fname", "lname", "sex", "race_type",
        "age_group_min", "age_group_max", "country", "country_iso", "class"
    ]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(parsed_data)

print(f"Saved {len(parsed_data)} entries to {output_file}")
