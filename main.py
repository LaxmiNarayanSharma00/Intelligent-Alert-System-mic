# File: main.py (Corrected)

import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
# (Req 6) Imports for Monitoring
from prometheus_fastapi_instrumentator import Instrumentator
from src.intelligent_alert_system.monitoring.logging_config import setup_logging

# (Req 7) Imports for Caching
import redis.asyncio as redis
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

# Core App Imports
from src.intelligent_alert_system.core.config import settings
from src.intelligent_alert_system.db.session import engine
from src.intelligent_alert_system.db.base import Base

# --- Import Routers (ONCE) ---
from src.intelligent_alert_system.api.v1 import alerts_router, token_router, dash_router

# --- (Req 6) Setup Logging ---
setup_logging()
logger = logging.getLogger(__name__)
# -----------------------------

def create_db_and_tables():
    Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# This tells the backend to trust your frontend
origins = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:5173",  # Default Vite dev port
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers (like Authorization)
)

# --- (Req 6) Expose /metrics endpoint ---
Instrumentator().instrument(app).expose(app)
logger.info("--- Prometheus /metrics endpoint exposed ---")


# --- (Req 7: Caching) Startup Event ---
@app.on_event("startup")
async def startup():
    create_db_and_tables()
    
    try:
        r = redis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}", 
            encoding="utf8"
        )
        await r.ping()
        FastAPICache.init(RedisBackend(r), prefix="fastapi-cache")
        logger.info("--- Successfully connected to Redis for caching ---")
    except Exception as e:
        logger.error(f"!!! Redis connection failed. Caching disabled. Error: {e}")


# --- (Req 8: Global Error Handling) ---
# This is the main handler for all UNEXPECTED errors (500s)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global handler to catch all unhandled exceptions.
    (Req 6) This is where we log the full stack trace.
    (Req 8) We return a standardized 500 error to the client.
    """
    logger.error(
        f"Unhandled exception: {exc}", 
        exc_info=True,  # This adds the stack trace
        extra={"request_url": str(request.url)}
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"An internal server error occurred: {str(exc)}"
        },
    )

# This handler is for EXPECTED errors (404s, 401s, etc.)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Custom handler for known HTTPExceptions.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

# --- API Routers (ONCE) ---
app.include_router(alerts_router.router, prefix=settings.API_V1_STR)
app.include_router(token_router.router, prefix=settings.API_V1_STR)
app.include_router(dash_router.router, prefix=settings.API_V1_STR)

@app.get("/", tags=["Root"])
def read_root():
    """
    A simple health check endpoint.
    """
    return {"status": "ok", "message": "Intelligent Alert System is running!"}
