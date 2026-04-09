# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("REFRESH_TOKEN")

REGION = os.getenv("REGION", "fe")
MARKETPLACE_ID = os.getenv("MARKETPLACE_ID", "A39IBJ37TRP1C6")

# SP-API Base URLs for regional endpoints
# Using "fe" mapping as used in the user's manual change
SP_API_BASE_URL = f"https://sellingpartnerapi-{REGION.split('-')[0]}.amazon.com"

# API Endpoints
SP_API_ENDPOINT = f"{SP_API_BASE_URL}/orders/2026-01-01/orders"
VENDOR_PO_ENDPOINT = f"{SP_API_BASE_URL}/vendor/orders/v1/purchaseOrders"
DATA_KIOSK_ENDPOINT = f"{SP_API_BASE_URL}/dataKiosk/2023-11-15/queries"
DATA_KIOSK_DOCUMENTS_ENDPOINT = f"{SP_API_BASE_URL}/dataKiosk/2023-11-15/documents"
DOCUMENTS_API_ENDPOINT = f"{SP_API_BASE_URL}/documents/2023-11-15/documents"
REPORTS_ENDPOINT = f"{SP_API_BASE_URL}/reports/2021-06-30/reports"
REPORTS_DOC_ENDPOINT = f"{SP_API_BASE_URL}/reports/2021-06-30/documents"