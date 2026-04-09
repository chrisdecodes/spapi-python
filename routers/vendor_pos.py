import requests
from fastapi import APIRouter, Query, HTTPException
from datetime import datetime, timedelta, timezone

from config import VENDOR_PO_ENDPOINT
from auth import get_lwa_access_token
from utils import store_payload_to_tables

router = APIRouter(tags=["Vendor Purchase Orders"])

@router.get("/vendor-purchase-orders")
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
