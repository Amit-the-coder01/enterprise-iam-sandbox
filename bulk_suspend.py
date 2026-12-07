import csv
import os
import requests

# 1. Load your Okta Domain and Token safely from environment variables
OKTA_DOMAIN = os.environ.get("OKTA_DOMAIN") # e.g., https://okta.com
API_TOKEN = os.environ.get("OKTA_TOKEN")

headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Authorization": f"SSWS {API_TOKEN}"
}

# 2. Read the HR leavers CSV file row by row
with open("leavers.csv", mode="r") as file:
    reader = csv.DictReader(file)
    
    for row in reader:
        user_email = row["email"].strip()
        
        # Step A: Find the user's Okta ID using their email
        search_url = f"{OKTA_DOMAIN}/api/v1/users/{user_email}"
        user_resp = requests.get(search_url, headers=headers)
        
        if user_resp.status_code == 200:
            user_data = user_resp.json()
            user_id = user_data["id"]
            current_status = user_data["status"]
            
            # Step B: Suspend the user via Okta Lifecycle API
            suspend_url = f"{OKTA_DOMAIN}/api/v1/users/{user_id}/lifecycle/suspend"
            suspend_resp = requests.post(suspend_url, headers=headers)
            
            if suspend_resp.status_code == 200:
                print(f"[SUCCESS] Suspended {user_email} (ID: {user_id})")
            else:
                print(f"[SKIPPED] {user_email} is already {current_status}")
        else:
            print(f"[NOT FOUND] Could not find {user_email} in Okta")
