from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificacionResponse(BaseModel):
    id: int
    titulo: str
    mensaje: str
    leida: bool
    fecha_creacion: datetime
    ciudadano_id: int
    tramite_id: int

    model_config = ConfigDict(from_attributes=True)