from sqlalchemy import Column, Integer, String
from .database import Base

class Vehiculo(Base):
    __tablename__ = "vehiculos"
    
    id = Column(Integer, primary_key=True, index=True)
    patente = Column(String(10), unique=True, nullable=False)
    nombre_responsable = Column(String(100), nullable=False)
    contacto_responsable = Column(String(50), nullable=False)