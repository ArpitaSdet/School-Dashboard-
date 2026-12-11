from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import CORS_ORIGINS
from .database import SessionLocal, get_active_dialect, init_db
from .routers import auth, data
from .seed import seed_all


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_all(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Arkashine School Innovation Lab (SIL) API",
    version="2.0.0",
    description="FastAPI + PostgreSQL backend for multi-role School Dashboard.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=r"https://.*\.onrender\.com|http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(data.router)


@app.get("/")
def root():
    return {
        "service": "Arkashine SIL Backend",
        "database": get_active_dialect(),
        "docs": "/docs",
    }
