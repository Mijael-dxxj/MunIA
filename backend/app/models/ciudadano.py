
from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.orm import relationship

from app.database import Base


class Ciudadano(Base):
    __tablename__ = "ciudadanos"

    id = Column(Integer, primary_key=True, index=True)
    nombres = Column(String(100), nullable=False)
    apellidos = Column(String(100), nullable=False)
    tipo_documento = Column(String(20), default="DNI", nullable=False)
    numero_documento = Column(String(20), unique=True, nullable=False)
    correo = Column(String(150), nullable=True)
    telefono = Column(String(20), nullable=True)

    fecha_registro = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    tramites = relationship(
        "Tramite",
        back_populates="ciudadano"
    )
