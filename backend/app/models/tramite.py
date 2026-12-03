
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, ForeignKey, func
)
from sqlalchemy.orm import relationship

from app.database import Base

from sqlalchemy import Boolean


class Tramite(Base):
    __tablename__ = "tramites"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(30), unique=True, nullable=False)
    asunto = Column(String(200), nullable=False)
    tipo = Column(String(100), nullable=False)
    descripcion = Column(Text, nullable=True)
    urgente = Column(Boolean, default=False, nullable=False)
    documentos_completos = Column(Boolean, default=False, nullable=False)
    tipo_critico = Column(Boolean, default=False, nullable=False)

    estado = Column(
        String(30),
        default="pendiente",
        nullable=False
    )

    prioridad = Column(
        String(30),
        default="normal",
        nullable=False
    )

    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    fecha_actualizacion = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    ciudadano_id = Column(
        Integer,
        ForeignKey("ciudadanos.id"),
        nullable=False
    )

    ciudadano = relationship(
        "Ciudadano",
        back_populates="tramites"
    )

    documentos = relationship(
        "Documento",
        back_populates="tramite",
        cascade="all, delete-orphan"
    )