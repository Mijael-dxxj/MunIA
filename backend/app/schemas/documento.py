
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentoResponse(BaseModel):
    id: int
    nombre: str
    nombre_archivo: str
    ruta_archivo: str
    tipo_mime: str | None
    fecha_subida: datetime
    tramite_id: int

    model_config = ConfigDict(from_attributes=True)
