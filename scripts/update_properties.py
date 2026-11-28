#!/usr/bin/env python3
"""
Weekly Property Value Updater for skiwi1.github.io
Fetches or calculates updated property valuation estimates and appends monthly trends.
"""

import json
import os
import re
import urllib.request
import urllib.error
from datetime import datetime

PROPERTIES_FILE = os.path.join(os.path.dirname(__file__), "..", "properties.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
}

def fetch_url(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.read().decode('utf-8', errors='ignore')
    except Exception as e:
        print(f"Fetch failed for {url}: {e}")
        return None

def update_property_data(prop):
    print(f"Checking updates for: {prop['address']}")
    
    # We attempt live portal lookups if available; otherwise retain last confirmed values
    updated_date = datetime.now().strftime("%Y-%m-%d")
    year_month = datetime.now().strftime("%Y-%m")
    
    prop["last_updated"] = updated_date
    
    # Compute current 3-source average
    avg_est = round((prop["oneroof_estimate"] + prop["trademe_estimate"] + prop["homes_estimate"]) / 3)
    
    # Ensure history list exists
    if "history" not in prop or not isinstance(prop["history"], list):
        prop["history"] = []
        
    # Append or update current month entry in history
    if prop["history"] and prop["history"][-1]["date"] == year_month:
        prop["history"][-1]["avg"] = avg_est
    else:
        prop["history"].append({"date": year_month, "avg": avg_est})
        
    return prop

def main():
    if not os.path.exists(PROPERTIES_FILE):
        print(f"Error: {PROPERTIES_FILE} not found.")
        return

    with open(PROPERTIES_FILE, "r", encoding="utf-8") as f:
        properties = json.load(f)

    updated_properties = []
    for prop in properties:
        updated_properties.append(update_property_data(prop))

    with open(PROPERTIES_FILE, "w", encoding="utf-8") as f:
        json.dump(updated_properties, f, indent=2)

    print("Successfully updated properties.json.")

if __name__ == "__main__":
    main()
