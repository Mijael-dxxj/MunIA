
import os
import uuid

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form,
    status,
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.documento import Documento
from app.models.tramite import Tramite
from app.schemas.documento import DocumentoResponse

from app.api.auth import obtener_usuario_actual


router = APIRouter(prefix="/documentos", tags=["Documentos"], dependencies=[Depends(obtener_usuario_actual)])

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "storage" / "documentos"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post(
    "/",
    response_model=DocumentoResponse,
    status_code=status.HTTP_201_CREATED
)
def subir_documento(
    nombre: str = Form(...),
    tramite_id: int = Form(...),
    archivo: UploadFile = File(...),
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

    if archivo.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Solo se permiten documentos PDF"
        )

    contenido = archivo.file.read()

    if len(contenido) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="El documento supera el límite de 10 MB"
        )

    if not contenido.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="El archivo no contiene una cabecera PDF válida"
        )

    nombre_original = Path(archivo.filename or "documento.pdf").name
    nombre_guardado = f"{uuid.uuid4().hex}.pdf"
    ruta = UPLOAD_DIR / nombre_guardado

    try:
        with open(ruta, "wb") as archivo_destino:
            archivo_destino.write(contenido)

        documento = Documento(
            nombre=nombre,
            nombre_archivo=nombre_original,
            ruta_archivo=str(ruta),
            tipo_mime="application/pdf",
            tramite_id=tramite_id
        )

        db.add(documento)
        db.commit()
        db.refresh(documento)

        return documento

    except Exception:
        db.rollback()

        if ruta.exists():
            os.remove(ruta)

        raise HTTPException(
            status_code=500,
            detail="No se pudo guardar el documento"
        )


@router.get("/", response_model=list[DocumentoResponse])
def listar_documentos(db: Session = Depends(get_db)):
    return db.query(Documento).order_by(
        Documento.id.desc()
    ).all()


@router.get("/tramite/{tramite_id}", response_model=list[DocumentoResponse])
def listar_documentos_tramite(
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

    return db.query(Documento).filter(
        Documento.tramite_id == tramite_id
    ).all()


@router.delete("/{documento_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_documento(
    documento_id: int,
    db: Session = Depends(get_db)
):
    documento = db.query(Documento).filter(
        Documento.id == documento_id
    ).first()

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado"
        )

    ruta = Path(documento.ruta_archivo)

    db.delete(documento)
    db.commit()

    if ruta.exists():
        ruta.unlink()

    return None

