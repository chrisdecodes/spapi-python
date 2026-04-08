from utils import load_query
from config import DATA_KIOSK_DOCUMENTS_ENDPOINT
import os
import json
import requests
from fastapi import FastAPI, Query, HTTPException, Body
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone
from config import (
    MARKETPLACE_ID, 
    SP_API_ENDPOINT, 
    VENDOR_PO_ENDPOINT, 
    DATA_KIOSK_ENDPOINT, 
    DOCUMENTS_API_ENDPOINT
)
from auth import get_lwa_access_token
from utils import store_payload_to_tables

app = FastAPI(title="Amazon SP-API Utility")

# --- Endpoints ---

@app.get("/vendor-purchase-orders")
def get_vendor_purchase_orders(
    sortOrder: str = Query(None, description="Sort order: ASC or DESC"),
    nextToken: str = Query(None, description="Next token for pagination")
):
    """Fetch Vendor POs (90 days), save locally, and return data."""
    # 1. Prepare Request
    ninety_days_ago = datetime.now(timezone.utc) - timedelta(days=90)
    created_after = ninety_days_ago.strftime("%Y-%m-%dT%H:%M:%SZ")
    access_token = get_lwa_access_token()
    
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token,
        "User-Agent": "MySPAPIApp/1.0 (Language=Python; Platform=Windows/11)"
    }
    params = {"createdAfter": created_after, "limit": 10}
    if sortOrder:
        params["sortOrder"] = sortOrder
    if nextToken:
        params["nextToken"] = nextToken

    try:
        # 2. Fetch from SP-API
        response = requests.get(VENDOR_PO_ENDPOINT, headers=headers, params=params)
        response.raise_for_status()
        raw_data = response.json()
        
        # # 3. Save Raw JSON
        # os.makedirs("data/raw_pos", exist_ok=True)
        # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # json_filename = f"data/raw_pos/vendor_pos_{timestamp}.json"
        # with open(json_filename, "w") as f:
        #     json.dump(raw_data, f, indent=4)
        
        # 4. Store in Two Tables (CSVs)
        saved_files = store_payload_to_tables(raw_data, output_dir="data")
        
        return {
            "status": "success",
            "count": len(raw_data.get('payload', {}).get('orders', []) or raw_data.get('payload', {}).get('purchaseOrders', [])),
            "csv_saved": saved_files,
            "data": raw_data
        }
    except Exception as e:
        error_resp = getattr(e, 'response', None)
        raise HTTPException(
            status_code=error_resp.status_code if error_resp else 500,
            detail=error_resp.text if error_resp else str(e)
        )

# -- Data Kiosk Flow Endpoints --

@app.get("/datakiosk/verify")
def verify_datakiosk_access():
    """Programmatically verify if store credentials have Data Kiosk access."""
    access_token = get_lwa_access_token()
    headers = {
        "Content-Type": "application/json",
        "x-amz-access-token": access_token
    }
    # Minimal possible GraphQL query
    body = {"query": "{ vendors { sales { detail { date } } } }"}
    
    try:
        response = requests.post(DATA_KIOSK_ENDPOINT, headers=headers, json=body)
        if response.status_code == 202:
            return {"status": "Authorized", "message": "Data Kiosk access is working correctly."}
        elif response.status_code == 403:
            return {
                "status": "Unauthorized", 
                "message": "Access Denied (403). Store credentials likely do NOT have the Data Kiosk role authorized in the Developer Console.",
                "details": response.json()
            }
        else:
            return {"status": "Error", "code": response.status_code, "details": response.text}
    except Exception as e:
        return {"status": "Error", "message": str(e)}

class DataKioskQuery(BaseModel):
    query: str
    paginationToken: str = None

@app.post("/datakiosk/query")
def create_datakiosk_query(data: DataKioskQuery):
    """Step 1: Create a Data Kiosk query."""
    access_token = get_lwa_access_token()
    headers = {
        "Content-Type": "application/json",
        "x-amz-access-token": access_token
    }
    
    body = {"query": data.query}
    if data.paginationToken:
        body["paginationToken"] = data.paginationToken
    
    response = requests.post(DATA_KIOSK_ENDPOINT, headers=headers, json=body)
    if response.status_code != 202:
        return {"status_code": response.status_code, "response": response.json()}
    
    return response.json()

@app.get("/datakiosk/queries")
def get_datakiosk_queries(
    pageSize: int = Query(None, ge=1, le=100, description="The maximum number of queries to return in a single call."),
    processingStatuses: list[str] = Query(None, description="A list of processing statuses (CANCELLED, DONE, FATAL, IN_PROGRESS, IN_QUEUE)."),
    paginationToken: str = Query(None, description="A token used for pagination.")
):
    """List Data Kiosk queries with optional filtering."""
    access_token = get_lwa_access_token()
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token,
        "User-Agent": "MySPAPIApp/1.0 (Language=Python; Platform=Windows/11)"
    }
    
    params = {}
    if pageSize:
        params["pageSize"] = pageSize
    if processingStatuses:
        # SP-API typically expects comma-separated values for arrays in query parameters
        params["processingStatuses"] = ",".join(processingStatuses)
    if paginationToken:
        params["paginationToken"] = paginationToken
        
    response = requests.get(DATA_KIOSK_ENDPOINT, headers=headers, params=params)
    return response.json()

@app.get("/datakiosk/getdocument/{document_id}")
def get_document(document_id: str):
    """Get a document from the Data Kiosk."""
    access_token = get_lwa_access_token()
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token
    }
    
    response = requests.get(f"{DATA_KIOSK_DOCUMENTS_ENDPOINT}/{document_id}", headers=headers)
    return response.json()

@app.post("/datakiosk/create-query")
def create_vendor_analytics_query():
    access_token = get_lwa_access_token()

    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token
    }

    query = load_query("cross_domain.graphql")
    # print(query)

    response = requests.post(
        DATA_KIOSK_ENDPOINT,
        headers=headers,
        json={"query": query}
    )

    return response.json()

# Later
@app.get("/datakiosk/queries/{query_id}")
def check_query_status(query_id: str):
    """Step 2: Check processing status of a Data Kiosk query."""
    access_token = get_lwa_access_token()
    headers = {"x-amz-access-token": access_token}
    
    response = requests.get(f"{DATA_KIOSK_ENDPOINT}/{query_id}", headers=headers)
    return response.json()

# @app.get("/datakiosk/document/{document_id}")
# def get_document_metadata(document_id: str):
#     """Step 3: Get the download URL for a completed query."""
#     access_token = get_lwa_access_token()
#     headers = {"x-amz-access-token": access_token}
    
#     response = requests.get(f"{DOCUMENTS_API_ENDPOINT}/{document_id}", headers=headers)
#     return response.json()