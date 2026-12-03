
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from fastapi import Depends
from app.api.auth import obtener_usuario_actual

from app.database import get_db
from app.models.ciudadano import Ciudadano
from app.schemas.ciudadano import (
    CiudadanoCreate,
    CiudadanoUpdate,
    CiudadanoResponse
)

router = APIRouter(
    prefix="/ciudadanos",
    tags=["Ciudadanos"],
     dependencies=[Depends(obtener_usuario_actual)]
)


@router.post(
    "/",
    response_model=CiudadanoResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_ciudadano(
    datos: CiudadanoCreate,
    db: Session = Depends(get_db)
):
    existente = db.query(Ciudadano).filter(
        Ciudadano.numero_documento == datos.numero_documento
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Ya existe un ciudadano con ese número de documento"
        )

    ciudadano = Ciudadano(**datos.model_dump())

    try:
        db.add(ciudadano)
        db.commit()
        db.refresh(ciudadano)
        return ciudadano
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo registrar: existe un dato duplicado"
        )


@router.get("/", response_model=list[CiudadanoResponse])
def listar_ciudadanos(db: Session = Depends(get_db)):
    return db.query(Ciudadano).order_by(Ciudadano.id.desc()).all()


@router.get("/{ciudadano_id}", response_model=CiudadanoResponse)
def obtener_ciudadano(
    ciudadano_id: int,
    db: Session = Depends(get_db)
):
    ciudadano = db.query(Ciudadano).filter(
        Ciudadano.id == ciudadano_id
    ).first()

    if not ciudadano:
        raise HTTPException(
            status_code=404,
            detail="Ciudadano no encontrado"
        )

    return ciudadano


@router.put("/{ciudadano_id}", response_model=CiudadanoResponse)
def actualizar_ciudadano(
    ciudadano_id: int,
    datos: CiudadanoUpdate,
    db: Session = Depends(get_db)
):
    ciudadano = db.query(Ciudadano).filter(
        Ciudadano.id == ciudadano_id
    ).first()

    if not ciudadano:
        raise HTTPException(
            status_code=404,
            detail="Ciudadano no encontrado"
        )

    cambios = datos.model_dump(exclude_unset=True)

    if "numero_documento" in cambios:
        duplicado = db.query(Ciudadano).filter(
            Ciudadano.numero_documento == cambios["numero_documento"],
            Ciudadano.id != ciudadano_id
        ).first()

        if duplicado:
            raise HTTPException(
                status_code=409,
                detail="Ese número de documento ya pertenece a otro ciudadano"
            )

    for campo, valor in cambios.items():
        setattr(ciudadano, campo, valor)

    try:
        db.commit()
        db.refresh(ciudadano)
        return ciudadano
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar el ciudadano"
        )


@router.delete("/{ciudadano_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_ciudadano(
    ciudadano_id: int,
    db: Session = Depends(get_db)
):
    ciudadano = db.query(Ciudadano).filter(
        Ciudadano.id == ciudadano_id
    ).first()

    if not ciudadano:
        raise HTTPException(
            status_code=404,
            detail="Ciudadano no encontrado"
        )

    if ciudadano.tramites:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: el ciudadano tiene trámites asociados"
        )

    db.delete(ciudadano)
    db.commit()
    return None
