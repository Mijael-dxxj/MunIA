
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario
from sqlalchemy.exc import IntegrityError

from app.security import verify_password, hash_password

from app.schemas.usuario import (
    UsuarioPerfilActualizar,
    UsuarioPasswordActualizar,
)


load_dotenv()

SECRET_KEY = os.getenv("AUTH_SECRET_KEY")
ALGORITHM = os.getenv("AUTH_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)

if not SECRET_KEY:
    raise RuntimeError("Falta configurar AUTH_SECRET_KEY en el archivo .env")


router = APIRouter(prefix="/auth", tags=["Autenticación"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def crear_token(usuario: Usuario):
    expiracion = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(usuario.id),
        "role": usuario.rol,
        "exp": expiracion
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def obtener_usuario_actual(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credenciales_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido o expirado.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        usuario_id = payload.get("sub")

        if usuario_id is None:
            raise credenciales_invalidas

        usuario_id = int(usuario_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise credenciales_invalidas

    usuario = db.query(Usuario).filter(
        Usuario.id == usuario_id
    ).first()

    if not usuario or not usuario.activo:
        raise credenciales_invalidas

    return usuario


@router.post("/login")
def iniciar_sesion(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    correo = form_data.username.strip().lower()

    usuario = db.query(Usuario).filter(
        Usuario.correo == correo
    ).first()

    if (
        not usuario
        or not usuario.activo
        or not verify_password(
            form_data.password,
            usuario.password_hash
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = crear_token(usuario)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "correo": usuario.correo,
            "rol": usuario.rol
        }
    }


@router.get("/me")
def obtener_perfil(
    usuario: Usuario = Depends(obtener_usuario_actual)
):
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "correo": usuario.correo,
        "rol": usuario.rol,
        "activo": usuario.activo
    }
@router.patch("/me")
def actualizar_perfil(
    datos: UsuarioPerfilActualizar,
    usuario: Usuario = Depends(obtener_usuario_actual),
    db: Session = Depends(get_db)
):
    correo = datos.correo.strip().lower()
    nombre = datos.nombre.strip()

    if not nombre:
        raise HTTPException(
            status_code=400,
            detail="El nombre no puede estar vacío."
        )

    if "@" not in correo or "." not in correo.split("@")[-1]:
        raise HTTPException(
            status_code=400,
            detail="Ingresa un correo electrónico válido."
        )

    usuario_existente = db.query(Usuario).filter(
        Usuario.correo == correo,
        Usuario.id != usuario.id
    ).first()

    if usuario_existente:
        raise HTTPException(
            status_code=409,
            detail="Ese correo electrónico ya está registrado."
        )

    usuario.nombre = nombre
    usuario.correo = correo

    try:
        db.commit()
        db.refresh(usuario)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar el correo."
        )

    return {
        "mensaje": "Perfil actualizado correctamente.",
        "user": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "correo": usuario.correo,
            "rol": usuario.rol,
            "activo": usuario.activo
        }
    }


@router.patch("/me/password")
def actualizar_password(
    datos: UsuarioPasswordActualizar,
    usuario: Usuario = Depends(obtener_usuario_actual),
    db: Session = Depends(get_db)
):
    if not verify_password(
        datos.password_actual,
        usuario.password_hash
    ):
        raise HTTPException(
            status_code=400,
            detail="La contraseña actual es incorrecta."
        )

    if datos.password_actual == datos.password_nueva:
        raise HTTPException(
            status_code=400,
            detail="La nueva contraseña debe ser diferente."
        )

    usuario.password_hash = hash_password(datos.password_nueva)

    db.commit()

    return {
        "mensaje": "Contraseña actualizada correctamente."
    }