from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.notificacion import Notificacion
from app.models.ciudadano import Ciudadano
from app.schemas.notificacion import NotificacionResponse

from app.api.auth import obtener_usuario_actual

router = APIRouter(prefix="/notificaciones",
    tags=["Notificaciones"], dependencies=[Depends(obtener_usuario_actual)])


@router.get(
    "/ciudadano/{ciudadano_id}",
    response_model=list[NotificacionResponse]
)
def listar_notificaciones(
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

    return (
        db.query(Notificacion)
        .filter(Notificacion.ciudadano_id == ciudadano_id)
        .order_by(Notificacion.fecha_creacion.desc())
        .all()
    )


@router.get("/ciudadano/{ciudadano_id}/no-leidas/count")
def contar_no_leidas(
    ciudadano_id: int,
    db: Session = Depends(get_db)
):
    cantidad = db.query(Notificacion).filter(
        Notificacion.ciudadano_id == ciudadano_id,
        Notificacion.leida.is_(False)
    ).count()

    return {"no_leidas": cantidad}


@router.put("/{notificacion_id}/leer")
def marcar_como_leida(
    notificacion_id: int,
    db: Session = Depends(get_db)
):
    notificacion = db.query(Notificacion).filter(
        Notificacion.id == notificacion_id
    ).first()

    if not notificacion:
        raise HTTPException(
            status_code=404,
            detail="Notificación no encontrada"
        )

    notificacion.leida = True
    db.commit()

    return {"message": "Notificación marcada como leída"}


@router.put("/ciudadano/{ciudadano_id}/leer-todas")
def marcar_todas_como_leidas(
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

    db.query(Notificacion).filter(
        Notificacion.ciudadano_id == ciudadano_id,
        Notificacion.leida.is_(False)
    ).update(
        {Notificacion.leida: True},
        synchronize_session=False
    )

    db.commit()

    return {"message": "Todas las notificaciones fueron marcadas como leídas"}