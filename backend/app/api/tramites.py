
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.api.auth import obtener_usuario_actual

from app.database import get_db
from app.models.tramite import Tramite
from app.models.ciudadano import Ciudadano
from app.models.notificacion import Notificacion
from app.schemas.tramite import (
    TramiteCreate,
    TramiteUpdate,
    TramiteResponse,
)

router = APIRouter(prefix="/tramites", tags=["Trámites"], dependencies=[Depends(obtener_usuario_actual)])


@router.post(
    "/",
    response_model=TramiteResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_tramite(datos: TramiteCreate, db: Session = Depends(get_db)):
    ciudadano = db.query(Ciudadano).filter(
        Ciudadano.id == datos.ciudadano_id
    ).first()

    if not ciudadano:
        raise HTTPException(
            status_code=404,
            detail="El ciudadano asociado no existe"
        )

    existente = db.query(Tramite).filter(
        Tramite.codigo == datos.codigo
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Ya existe un trámite con ese código"
        )

    tramite = Tramite(**datos.model_dump())

    try:
        db.add(tramite)
        db.flush()

        notificacion = Notificacion(
            titulo="Trámite registrado",
            mensaje=(
                f"Tu trámite {tramite.codigo} - {tramite.asunto} "
                "ha sido registrado correctamente. "
                f"Estado actual: {tramite.estado}."
            ),
            ciudadano_id=tramite.ciudadano_id,
            tramite_id=tramite.id
        )

        db.add(notificacion)
        db.commit()
        db.refresh(tramite)

        return tramite

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo registrar el trámite por un dato duplicado o inválido"
        )


@router.get("/", response_model=list[TramiteResponse])
def listar_tramites(db: Session = Depends(get_db)):
    return db.query(Tramite).order_by(Tramite.id.desc()).all()


@router.get("/{tramite_id}", response_model=TramiteResponse)
def obtener_tramite(tramite_id: int, db: Session = Depends(get_db)):
    tramite = db.query(Tramite).filter(
        Tramite.id == tramite_id
    ).first()

    if not tramite:
        raise HTTPException(
            status_code=404,
            detail="Trámite no encontrado"
        )

    return tramite


@router.put("/{tramite_id}", response_model=TramiteResponse)
def actualizar_tramite(
    tramite_id: int,
    datos: TramiteUpdate,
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

    estado_anterior = tramite.estado
    cambios = datos.model_dump(exclude_unset=True)

    if "ciudadano_id" in cambios:
        ciudadano = db.query(Ciudadano).filter(
            Ciudadano.id == cambios["ciudadano_id"]
        ).first()

        if not ciudadano:
            raise HTTPException(
                status_code=404,
                detail="El ciudadano asociado no existe"
            )

    if "codigo" in cambios:
        duplicado = db.query(Tramite).filter(
            Tramite.codigo == cambios["codigo"],
            Tramite.id != tramite_id
        ).first()

        if duplicado:
            raise HTTPException(
                status_code=409,
                detail="Ese código ya pertenece a otro trámite"
            )

    for campo, valor in cambios.items():
        setattr(tramite, campo, valor)

    try:
        if (
            "estado" in cambios
            and cambios["estado"] != estado_anterior
        ):
            db.add(
                Notificacion(
                    titulo="Actualización de trámite",
                    mensaje=(
                        f"El trámite {tramite.codigo} - {tramite.asunto} "
                        f"cambió de estado: {estado_anterior} "
                        f"→ {tramite.estado}."
                    ),
                    ciudadano_id=tramite.ciudadano_id,
                    tramite_id=tramite.id
                )
            )

        db.commit()
        db.refresh(tramite)

        return tramite

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar el trámite"
        )


@router.delete(
    "/{tramite_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def eliminar_tramite(tramite_id: int, db: Session = Depends(get_db)):
    tramite = db.query(Tramite).filter(
        Tramite.id == tramite_id
    ).first()

    if not tramite:
        raise HTTPException(
            status_code=404,
            detail="Trámite no encontrado"
        )

    db.delete(tramite)
    db.commit()

    return None
