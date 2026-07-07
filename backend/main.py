import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import APP_TITLE, APP_VERSION, HOST, PORT
from database import create_tables, SessionLocal
from routers import admin, auth, devices, reports
from services import device_service


async def unreachable_checker():
    while True:
        await asyncio.sleep(60)
        db = SessionLocal()
        try:
            device_service.check_unreachable_devices(db)
        finally:
            db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    asyncio.create_task(unreachable_checker())
    yield


app = FastAPI(title=APP_TITLE, version=APP_VERSION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(devices.router)
app.include_router(admin.router)
app.include_router(reports.router)

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

# Panel sayfaları — hepsini index.html'e yönlendir
@app.get("/")
@app.get("/status")
@app.get("/map")
@app.get("/devices")
@app.get("/users")
@app.get("/reports")
def serve_spa():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
