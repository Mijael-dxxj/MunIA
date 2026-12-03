
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class TramiteCreate(BaseModel):
    codigo: str = Field(min_length=3, max_length=30)
    asunto: str = Field(min_length=3, max_length=200)
    tipo: str = Field(min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, max_length=2000)
    estado: str = Field(default="pendiente", min_length=2, max_length=30)
    prioridad: str = Field(default="normal", min_length=2, max_length=30)
    ciudadano_id: int = Field(gt=0)
    urgente: bool = False
    documentos_completos: bool = False
    tipo_critico: bool = False

    @field_validator("codigo")
    @classmethod
    def validar_codigo(cls, valor):
        valor = valor.strip().upper()

        if not valor:
            raise ValueError("El código es obligatorio")

        return valor

    @field_validator("asunto", "tipo")
    @classmethod
    def validar_textos(cls, valor):
        valor = " ".join(valor.split())

        if not valor:
            raise ValueError("Este campo no puede estar vacío")

        return valor

    @field_validator("descripcion")
    @classmethod
    def limpiar_descripcion(cls, valor):
        if valor is None:
            return None

        valor = valor.strip()
        return valor or None

    @field_validator("estado", "prioridad")
    @classmethod
    def validar_estado_prioridad(cls, valor):
        valor = valor.strip().lower()

        if not valor:
            raise ValueError("Este campo no puede estar vacío")

        return valor


class TramiteUpdate(BaseModel):
    codigo: str | None = Field(default=None, min_length=3, max_length=30)
    asunto: str | None = Field(default=None, min_length=3, max_length=200)
    tipo: str | None = Field(default=None, min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, max_length=2000)
    estado: str | None = Field(default=None, min_length=2, max_length=30)
    prioridad: str | None = Field(default=None, min_length=2, max_length=30)
    ciudadano_id: int | None = Field(default=None, gt=0)
    urgente: bool | None = None
    documentos_completos: bool | None = None
    tipo_critico: bool | None = None

    @field_validator("codigo")
    @classmethod
    def validar_codigo(cls, valor):
        if valor is None:
            return None

        valor = valor.strip().upper()

        if not valor:
            raise ValueError("El código no puede estar vacío")

        return valor

    @field_validator("asunto", "tipo")
    @classmethod
    def validar_textos(cls, valor):
        if valor is None:
            return None

        valor = " ".join(valor.split())

        if not valor:
            raise ValueError("Este campo no puede estar vacío")

        return valor

    @field_validator("descripcion")
    @classmethod
    def limpiar_descripcion(cls, valor):
        if valor is None:
            return None

        valor = valor.strip()
        return valor or None

    @field_validator("estado", "prioridad")
    @classmethod
    def validar_estado_prioridad(cls, valor):
        if valor is None:
            return None

        valor = valor.strip().lower()

        if not valor:
            raise ValueError("Este campo no puede estar vacío")

        return valor


class TramiteResponse(BaseModel):
    id: int
    codigo: str
    asunto: str
    tipo: str
    descripcion: str | None
    estado: str
    prioridad: str
    fecha_registro: datetime
    fecha_actualizacion: datetime | None
    ciudadano_id: int
    urgente: bool
    documentos_completos: bool
    tipo_critico: bool

    model_config = ConfigDict(from_attributes=True)
