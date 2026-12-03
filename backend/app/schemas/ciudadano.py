
import re
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class CiudadanoCreate(BaseModel):
    nombres: str = Field(min_length=2, max_length=100)
    apellidos: str = Field(min_length=2, max_length=100)
    tipo_documento: str = Field(default="DNI", max_length=20)
    numero_documento: str = Field(min_length=1, max_length=20)
    correo: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=20)

    @field_validator("nombres", "apellidos")
    @classmethod
    def validar_nombres(cls, valor):
        valor = " ".join(valor.split())

        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s'-]+", valor):
            raise ValueError("Solo se permiten letras en este campo")

        return valor

    @field_validator("tipo_documento")
    @classmethod
    def validar_tipo_documento(cls, valor):
        valor = valor.strip().upper()

        if not valor:
            raise ValueError("El tipo de documento es obligatorio")

        return valor

    @field_validator("numero_documento")
    @classmethod
    def limpiar_documento(cls, valor):
        valor = valor.strip().upper()

        if not re.fullmatch(r"[A-Z0-9-]{1,20}", valor):
            raise ValueError("El número de documento contiene caracteres inválidos")

        return valor

    @model_validator(mode="after")
    def validar_documento_segun_tipo(self):
        if self.tipo_documento == "DNI":
            if not re.fullmatch(r"\d{8}", self.numero_documento):
                raise ValueError("El DNI debe contener exactamente 8 dígitos")

        return self

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor):
        if valor is None or not valor.strip():
            return None

        valor = valor.strip().lower()

        patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(patron, valor):
            raise ValueError("El correo electrónico no tiene un formato válido")

        return valor

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, valor):
        if valor is None or not valor.strip():
            return None

        valor = valor.strip()

        if not re.fullmatch(r"[0-9+\-\s()]{7,20}", valor):
            raise ValueError("El número de teléfono no tiene un formato válido")

        return valor


class CiudadanoUpdate(BaseModel):
    nombres: str | None = Field(default=None, min_length=2, max_length=100)
    apellidos: str | None = Field(default=None, min_length=2, max_length=100)
    tipo_documento: str | None = Field(default=None, max_length=20)
    numero_documento: str | None = Field(default=None, min_length=1, max_length=20)
    correo: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=20)

    @field_validator("nombres", "apellidos")
    @classmethod
    def validar_nombres(cls, valor):
        if valor is None:
            return None

        valor = " ".join(valor.split())

        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s'-]+", valor):
            raise ValueError("Solo se permiten letras en este campo")

        return valor

    @field_validator("tipo_documento")
    @classmethod
    def validar_tipo_documento(cls, valor):
        if valor is None:
            return None

        valor = valor.strip().upper()

        if not valor:
            raise ValueError("El tipo de documento no puede estar vacío")

        return valor

    @field_validator("numero_documento")
    @classmethod
    def validar_numero_documento(cls, valor):
        if valor is None:
            return None

        valor = valor.strip().upper()

        if not re.fullmatch(r"[A-Z0-9-]{1,20}", valor):
            raise ValueError("El número de documento contiene caracteres inválidos")

        return valor

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor):
        if valor is None or not valor.strip():
            return None

        valor = valor.strip().lower()

        if not re.fullmatch(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", valor):
            raise ValueError("El correo electrónico no tiene un formato válido")

        return valor

    @field_validator("telefono")
    @classmethod
    def validar_telefono(cls, valor):
        if valor is None or not valor.strip():
            return None

        valor = valor.strip()

        if not re.fullmatch(r"[0-9+\-\s()]{7,20}", valor):
            raise ValueError("El número de teléfono no tiene un formato válido")

        return valor


class CiudadanoResponse(BaseModel):
    id: int
    nombres: str
    apellidos: str
    tipo_documento: str
    numero_documento: str
    correo: str | None
    telefono: str | None
    fecha_registro: datetime

    model_config = ConfigDict(from_attributes=True)
