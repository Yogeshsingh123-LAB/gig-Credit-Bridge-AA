import sys
from pathlib import Path

# Ensure backend and credbridge monorepo root directories are present in sys.path
backend_dir = str(Path(__file__).resolve().parent.parent)
credbridge_dir = str(Path(__file__).resolve().parent.parent.parent)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
if credbridge_dir not in sys.path:
    sys.path.insert(0, credbridge_dir)

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from app.core.config import settings
from app.core.logging import logger
from app.api.v1.router import api_v1_router
from app.db.session import engine, SessionLocal
from app.db.base import Base
import app.models
from app.services.admin_service import seed_demo_accounts

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables in development/SQLite and seed demo accounts ONLY in development mode
    if settings.APP_ENV == "development":
        try:
            Base.metadata.create_all(bind=engine)
            db = SessionLocal()
            try:
                seed_demo_accounts(db)
            finally:
                db.close()
        except Exception as e:
            logger.warning(f"Database auto-creation/seeding error: {e}")

    logger.info(f"Starting {settings.APP_NAME} in environment: {settings.APP_ENV}")
    yield
    logger.info(f"Shutting down {settings.APP_NAME}")

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Configure CORS using explicit origin list (no wildcard regex)
cors_origins = (
    settings.CORS_ORIGINS 
    if isinstance(settings.CORS_ORIGINS, list) 
    else [settings.CORS_ORIGINS]
)
is_dev = settings.APP_ENV == "development"

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"] if is_dev else ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"] if is_dev else ["Authorization", "Content-Type"],
)

# Global Exception Handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error on {request.method} {request.url.path}")
    errors = jsonable_encoder(exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status": "error",
            "message": "Input validation error",
            "detail": errors,
            "details": errors
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected server error on {request.method} {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"status": "error", "message": "An internal server error occurred."}
    )

# Root Endpoint
@app.get("/", summary="Root Endpoint")
def read_root():
    return {"message": "CredBridge API is running"}

# Include API v1 Router
app.include_router(api_v1_router, prefix=settings.API_V1_STR)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=True)
