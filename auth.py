import requests
from config import CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN

def get_lwa_access_token():
    """Get LWA access token using refresh token."""
    url = "https://api.amazon.com/auth/o2/token"
    data = {
        "grant_type": "refresh_token",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN
    }
    response = requests.post(url, data=data)
    response.raise_for_status()
    return response.json()["access_token"]



    