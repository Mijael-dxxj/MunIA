
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db, Base, engine
from app import models
from app.api.ciudadanos import router as ciudadanos_router
from app.api.tramites import router as tramites_router
from app.api.documentos import router as documentos_router
from app.api.machine_learning import router as ml_router

from app.api.cv import router as cv_router

from app.api.auth import router as auth_router

from app.api.notificaciones import router as notificaciones_router
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=os.getenv("APP_NAME", "MunIA API"),
    description="Sistema inteligente de gestión municipal",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar las rutas 
app.include_router(ciudadanos_router)
app.include_router(tramites_router)
app.include_router(documentos_router)
app.include_router(ml_router)
app.include_router(cv_router)
app.include_router(notificaciones_router)
app.include_router(auth_router)

@app.get("/")
def root():
    return {
        "message": "Bienvenido a MunIA",
        "system": "Municipal Intelligence Assistant",
        "status": "online"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "MunIA API"
    }


@app.get("/health/database")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": "connected",
        "database": "munia_db",
        "message": "PostgreSQL conectado correctamente"
    }
