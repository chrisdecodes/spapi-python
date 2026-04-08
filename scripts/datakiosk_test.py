import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import time
import json
from config import SP_API_BASE_URL, DATA_KIOSK_ENDPOINT, DOCUMENTS_API_ENDPOINT
from auth import get_lwa_access_token

def test_datakiosk_access():
    """
    Verify Data Kiosk access and run a small query flow.
    """
    access_token = get_lwa_access_token()
    print("Authentication successful.")

    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token,
        "User-Agent": "MySPAPIApp/1.0 (Language=Python; Platform=Windows/11)"
    }

    # Small Query Flow
    # 1. createQuery
    # Note: Replace this with a valid Data Kiosk GraphQL query relevant for the store.
    # We use a very simple query for vendor purchase orders if available.
    query_body = {
        "query": "{ vendors { sales { detail { date, amount { value, currencyCode } } } } }"
    }
    
    print("\n1. createQuery: Starting Data Kiosk query...")
    try:
        response = requests.post(DATA_KIOSK_ENDPOINT, headers=headers, json=query_body)
        if response.status_code == 403:
            print("Access Denied: Store credentials likely do NOT have Data Kiosk access authorized.")
            print(f"Details: {response.text}")
            return
            
        response.raise_for_status()
        query_data = response.json()
        query_id = query_data.get("queryId")
        print(f"Query created successfully. Query ID: {query_id}")

        # 2. poll getQuery
        print("\n2. poll getQuery: Checking query status...")
        status = "PROCESSING"
        poll_count = 0
        while status in ["PROCESSING", "IN_QUEUE"] and poll_count < 10:
            time.sleep(15) # Wait between polls
            poll_resp = requests.get(f"{DATA_KIOSK_ENDPOINT}/{query_id}", headers=headers)
            poll_resp.raise_for_status()
            query_info = poll_resp.json()
            status = query_info.get("processingStatus")
            print(f"Current Status: {status}")
            poll_count += 1
            
        if status == "DONE":
            document_id = query_info.get("dataDocumentId")
            print(f"Query DONE! Data Document ID: {document_id}")
            
            # 3. fetch document metadata
            doc_url = f"{DOCUMENTS_API_ENDPOINT}/{document_id}"
            
            print(f"\n3. fetch document metadata: Getting download URL for {document_id}...")
            doc_resp = requests.get(doc_url, headers=headers)
            doc_resp.raise_for_status()
            doc_data = doc_resp.json()
            download_url = doc_data.get("downloadUrl")
            file_format = doc_data.get("fileFormat")
            
            print(f"Download URL acquired: {download_url[:100]}...")
            
            # 4. confirm file format
            print(f"\n4. confirm file format: Response format is: {file_format}")
            
        elif status == "FATAL":
            print(f"Query failed with FATAL error: {query_info.get('processingDetails')}")
        else:
            print(f"Query timed out or is in unexpected state: {status}")

    except Exception as e:
        print(f"An error occurred during Data Kiosk flow: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response details: {e.response.text}")

if __name__ == "__main__":
    test_datakiosk_access()
