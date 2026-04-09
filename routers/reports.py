import requests
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional

from config import REPORTS_ENDPOINT, REPORTS_DOC_ENDPOINT
from auth import get_lwa_access_token

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)

class CreateReportRequest(BaseModel):
    reportType: str = Field(
        ..., 
        description="The report type. Refer to Report Type Values for more information."
    )
    marketplaceIds: List[str] = Field(
        ..., 
        min_length=1, 
        max_length=25, 
        description="A list of marketplace identifiers. The report document's contents will contain data for all of the specified marketplaces."
    )
    dataStartTime: Optional[str] = Field(
        None, 
        description="The start of a date and time range, in ISO 8601 date time format, used for selecting the data to report. The default is now. The value must be prior to or equal to the current date and time."
    )
    dataEndTime: Optional[str] = Field(
        None, 
        description="The end of a date and time range, in ISO 8601 date time format, used for selecting the data to report. The default is now. The value must be prior to or equal to the current date and time."
    )

@router.post("/createreport")
def create_report(request: CreateReportRequest):
    """
    Create a report using the Reports API v2021-06-30.
    """
    access_token = get_lwa_access_token()
    headers = {
        "accept": "application/json",
        "Content-Type": "application/json",
        "x-amz-access-token": access_token
    }
    
    body = {
        "reportType": request.reportType,
        "marketplaceIds": request.marketplaceIds
    }
    
    if request.dataStartTime:
        body["dataStartTime"] = request.dataStartTime
        
    if request.dataEndTime:
        body["dataEndTime"] = request.dataEndTime
        
    try:
        response = requests.post(REPORTS_ENDPOINT, headers=headers, json=body)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        error_resp = getattr(e, 'response', None)
        status_code = error_resp.status_code if error_resp is not None else 500
        detail = error_resp.text if error_resp is not None else str(e)
        
        # Attempt to parse json error if possible for cleaner output
        if error_resp is not None:
            try:
                detail = error_resp.json()
            except Exception:
                pass
                
        raise HTTPException(
            status_code=status_code,
            detail=detail
        )

@router.get("/")
def get_reports(
    reportTypes: Optional[List[str]] = Query(
        None,
        description="A list of report types used to filter reports. Max 10.",
        min_items=1,
        max_items=10
    ),
    processingStatuses: Optional[List[str]] = Query(
        None, 
        description="A list of processing statuses used to filter reports.",
        min_items=1
    ),
    marketplaceIds: Optional[List[str]] = Query(
        None, 
        description="A list of marketplace identifiers."
    ),
    pageSize: int = Query(
        10, 
        ge=1, 
        le=100, 
        description="The maximum number of reports to return in a single call."
    ),
    createdSince: Optional[str] = Query(
        None, 
        description="The start of a date and time range, in ISO 8601 date time format, used for selecting reports."
    ),
    createdUntil: Optional[str] = Query(
        None, 
        description="The end of a date and time range, in ISO 8601 date time format, used for selecting reports."
    ),
    nextToken: Optional[str] = Query(
        None, 
        description="A token used for pagination."
    )
):
    """
    Returns report details for the reports that match the filters that you specify.
    Either reportTypes or nextToken is required.
    """
    if not reportTypes and not nextToken:
        raise HTTPException(
            status_code=400, 
            detail="Either 'reportTypes' or 'nextToken' must be provided."
        )

    access_token = get_lwa_access_token()
    headers = {
        "x-amz-access-token": access_token,
        "accept": "application/json"
    }
    
    params = {"pageSize": pageSize}
    if reportTypes:
        params["reportTypes"] = ",".join(reportTypes)
    if processingStatuses:
        params["processingStatuses"] = ",".join(processingStatuses)
    if marketplaceIds:
        params["marketplaceIds"] = ",".join(marketplaceIds)
    if createdSince:
        params["createdSince"] = createdSince
    if createdUntil:
        params["createdUntil"] = createdUntil
    if nextToken:
        params["nextToken"] = nextToken
        
    try:
        response = requests.get(REPORTS_ENDPOINT, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        error_resp = getattr(e, 'response', None)
        status_code = error_resp.status_code if error_resp is not None else 500
        detail = error_resp.text if error_resp is not None else str(e)
        
        if error_resp is not None:
            try:
                detail = error_resp.json()
            except Exception:
                pass
                
        raise HTTPException(status_code=status_code, detail=detail)

@router.get("/documents/{reportDocumentId}")
def get_report_document(reportDocumentId: str):
    """
    Returns the information required for retrieving a report document's contents.
    """
    access_token = get_lwa_access_token()
    headers = {
        "x-amz-access-token": access_token,
        "accept": "application/json"
    }
    
    url = f"{REPORTS_DOC_ENDPOINT}/{reportDocumentId}"
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        error_resp = getattr(e, 'response', None)
        status_code = error_resp.status_code if error_resp is not None else 500
        detail = error_resp.text if error_resp is not None else str(e)
        
        if error_resp is not None:
            try:
                detail = error_resp.json()
            except Exception:
                pass
                
        raise HTTPException(status_code=status_code, detail=detail)
