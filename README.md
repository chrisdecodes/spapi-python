# SP-API Vendor PO and Data Kiosk Utility

This project provides tools to interact with the Amazon Selling Partner API (SP-API) for Vendor Purchase Orders and Data Kiosk.

## Project Structure
- `main.py`: FastAPI server exposing endpoints for Vendor POs and Data Kiosk.
- `auth.py`: LWA Authentication helpers.
- `config.py`: Configuration and environment variable management.
- `utils.py`: Shared utility functions (e.g. data normalization).
- `scripts/`: Standalone scripts for testing and CLI use.
- `data/`: Folder to store raw JSON and normalized CSV output.

## Prerequisites
- Python 3.10+
- A valid Amazon SP-API Developer Account and credentials.
- `pip install -r requirements.txt`

## Configuration
1.  Copy `.env.example` to `.env`.
2.  Fill in your `CLIENT_ID`, `CLIENT_SECRET`, `REFRESH_TOKEN`, `REGION`, and `MARKETPLACE_ID`.

## Usage

### 1. FastAPI Server (Primary)
The recommended way to use this utility is through the FastAPI interface.
```bash
uvicorn main:app --reload
```
Access endpoints at `http://127.0.0.1:8000/docs`.

### 2. Standalone Scripts (CLI)
For quick testing without the web server:

**Fetch and Normalize Vendor POs:**
```bash
python scripts/fetch_and_normalize_po.py
```

**Verify Data Kiosk Access:**
```bash
python scripts/datakiosk_test.py
```

## Features
- **Secure Credentials**: All sensitive data is kept in `.env`.
- **Automated Retention**: Always fetches the last 90 days of Vendor POs.
- **Normalization**: Flattens nested JSON into a clean CSV schema for analysis.
- **Access Testing**: Validates Data Kiosk and Documents API permissions.

