from pydantic import BaseModel, Field


class UsuarioPerfilActualizar(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    correo: str = Field(min_length=5, max_length=150)


class UsuarioPasswordActualizar(BaseModel):
    password_actual: str = Field(min_length=1)
    password_nueva: str = Field(min_length=8, max_length=128)