from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    DateTime, ForeignKey, func
)

from app.database import Base


class Notificacion(Base):
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, index=True)

    titulo = Column(String(150), nullable=False)
    mensaje = Column(Text, nullable=False)

    leida = Column(Boolean, default=False, nullable=False)

    fecha_creacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    ciudadano_id = Column(
        Integer,
        ForeignKey("ciudadanos.id", ondelete="CASCADE"),
        nullable=False
    )

    tramite_id = Column(
        Integer,
        ForeignKey("tramites.id", ondelete="CASCADE"),
        nullable=False
    )