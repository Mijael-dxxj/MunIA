
from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.ml.prioridad import predecir_prioridad, precision

from datetime import datetime, timezone

from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.tramite import Tramite

from fastapi import Depends
from app.api.auth import obtener_usuario_actual

router = APIRouter(prefix="/ml", tags=["Machine Learning"], dependencies=[Depends(obtener_usuario_actual)])


class PrioridadRequest(BaseModel):
    dias_espera: int = Field(ge=0, le=3650)
    urgente: bool
    documentos_completos: bool
    tipo_critico: bool


@router.post("/prioridad")
def clasificar_prioridad(datos: PrioridadRequest):

    resultado = predecir_prioridad(
        dias_espera=datos.dias_espera,
        urgente=datos.urgente,
        documentos_completos=datos.documentos_completos,
        tipo_critico=datos.tipo_critico
    )

    return {
        "mensaje": "Prioridad estimada correctamente",
        "resultado": resultado,
        "precision_validacion": round(precision, 4),
        "advertencia": (
            "Modelo académico entrenado con datos sintéticos. "
            "La clasificación requiere revisión humana."
        )
    }


@router.get("/estado")
def estado_modelo():
    return {
        "modelo": "Random Forest",
        "estado": "entrenado",
        "precision_validacion": round(precision, 4),
        "origen_datos": "Sintéticos"
    }

@router.post("/tramite/{tramite_id}/prioridad")
def clasificar_tramite_guardado(
    tramite_id: int,
    db: Session = Depends(get_db)
):
    tramite = db.query(Tramite).filter(
        Tramite.id == tramite_id
    ).first()

    if not tramite:
        raise HTTPException(
            status_code=404,
            detail="Trámite no encontrado"
        )

    prioridad_anterior = tramite.prioridad

    fecha = tramite.fecha_registro

    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=timezone.utc)

    dias_espera = max(
        0,
        (datetime.now(timezone.utc) - fecha).days
    )

    resultado = predecir_prioridad(
        dias_espera=dias_espera,
        urgente=tramite.urgente,
        documentos_completos=tramite.documentos_completos,
        tipo_critico=tramite.tipo_critico
    )

    tramite.prioridad = resultado["prioridad"]
    db.commit()
    db.refresh(tramite)

    return {
        "mensaje": "Trámite clasificado correctamente",
        "tramite_id": tramite.id,
        "codigo": tramite.codigo,
        "dias_espera": dias_espera,
        "prioridad_anterior": prioridad_anterior,
        "resultado": resultado,
        "advertencia": (
            "Estimación académica con datos sintéticos. "
            "Requiere revisión humana."
        )
    }
