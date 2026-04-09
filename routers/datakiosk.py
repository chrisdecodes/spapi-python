import requests
from fastapi import APIRouter, Query, Body, HTTPException
from pydantic import BaseModel

from config import DATA_KIOSK_ENDPOINT, DATA_KIOSK_DOCUMENTS_ENDPOINT, DOCUMENTS_API_ENDPOINT
from auth import get_lwa_access_token
from utils import load_query

router = APIRouter(
    prefix="/datakiosk",
    tags=["Data Kiosk"]
)

@router.get("/verify")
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

@router.post("/query")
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

@router.get("/queries")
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

@router.get("/getdocument/{document_id}")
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

@router.post("/create-query")
def create_vendor_analytics_query():
    access_token = get_lwa_access_token()

    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token
    }

    query = load_query("cross_v3.graphql")
    # print(query)

    response = requests.post(
        DATA_KIOSK_ENDPOINT,
        headers=headers,
        json={"query": query}
    )

    return response.json()

# Later
@router.get("/queries/{query_id}")
def check_query_status(query_id: str):
    """Step 2: Check processing status of a Data Kiosk query."""
    access_token = get_lwa_access_token()
    headers = {"x-amz-access-token": access_token}
    
    response = requests.get(f"{DATA_KIOSK_ENDPOINT}/{query_id}", headers=headers)
    query_info = response.json()
    
    # If FATAL, attempt to get the error document info
    if query_info.get("processingStatus") == "FATAL" and query_info.get("errorDocumentId"):
        error_doc_id = query_info.get("errorDocumentId")
        doc_resp = requests.get(f"{DATA_KIOSK_DOCUMENTS_ENDPOINT}/{error_doc_id}", headers=headers)
        if doc_resp.status_code == 200:
            query_info["error_document_metadata"] = doc_resp.json()
            
    return query_info


# @router.get("/document/{document_id}")
# def get_document_metadata(document_id: str):
#     """Step 3: Get the download URL for a completed query."""
#     access_token = get_lwa_access_token()
#     headers = {"x-amz-access-token": access_token}
#     
#     response = requests.get(f"{DOCUMENTS_API_ENDPOINT}/{document_id}", headers=headers)
#     return response.json()
