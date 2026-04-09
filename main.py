from fastapi import FastAPI

from routers import datakiosk, vendor_pos, reports

app = FastAPI(title="Amazon SP-API Utility")

app.include_router(vendor_pos.router)
app.include_router(datakiosk.router)
app.include_router(reports.router)