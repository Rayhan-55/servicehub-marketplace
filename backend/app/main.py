"""FastAPI entrypoint for the multi-vendor service marketplace."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, engine
from app.routers import admin, auth, orders, services, vendor

settings = get_settings()
Base.metadata.create_all(bind=engine)  # dev convenience; use Alembic in production

app = FastAPI(title="Service Marketplace API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(services.router)
app.include_router(orders.router)
app.include_router(vendor.router)
app.include_router(admin.router)


@app.get("/health")
def health():
    return {"status": "ok"}
