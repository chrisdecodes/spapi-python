import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from datetime import datetime, timedelta, timezone
import requests
from config import VENDOR_PO_ENDPOINT
from auth import get_lwa_access_token
from utils import normalize_pos_to_csv

def fetch_vendor_purchase_orders():
    """
    Fetch Vendor purchase orders for the last 90 days and save raw JSON.
    """
    print("Fetching Vendor Purchase Orders...")
    
    # Calculate 90 days ago
    ninety_days_ago = datetime.now(timezone.utc) - timedelta(days=90)
    created_after = ninety_days_ago.strftime("%Y-%m-%dT%H:%M:%SZ")
    
    access_token = get_lwa_access_token()
    print("Successfully authenticated (LWA token acquired).")
    
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token,
        "User-Agent": "MySPAPIApp/1.0 (Language=Python; Platform=Windows/11)"
    }
    
    params = {
        "createdAfter": created_after,
        "limit": 100
    }

    # Create data directory if it doesn't exist
    os.makedirs("data/raw_pos", exist_ok=True)

    try:
        response = requests.get(VENDOR_PO_ENDPOINT, headers=headers, params=params)
        response.raise_for_status()
        
        raw_data = response.json()
        
        # Save raw JSON
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"data/raw_pos/vendor_pos_{timestamp}.json"
        with open(json_filename, "w") as f:
            json.dump(raw_data, f, indent=4)
        
        print(f"Raw PO data saved to: {json_filename}")
        return raw_data
        
    except Exception as e:
        print(f"Error fetching POs: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None

if __name__ == "__main__":
    raw_po_data = fetch_vendor_purchase_orders()
    if raw_po_data:
        csv_file = normalize_pos_to_csv(raw_po_data, output_dir="data")
        if csv_file:
            print(f"Normalized data saved to: {csv_file}")
        else:
            print("No data found to normalize.")

