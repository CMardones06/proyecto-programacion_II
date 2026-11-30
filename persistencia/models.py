from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from .database import Base

class Vehiculo(Base):
    __tablename__ = "vehiculos"
    
    id = Column(Integer, primary_key=True, index=True)
    patente = Column(String(10), unique=True, nullable=False)
    nombre_responsable = Column(String(100), nullable=False)
    contacto_responsable = Column(String(50), nullable=False)
    
class Estadia(Base):
    __tablename__ = "estadias"
    
    id = Column(Integer, primary_key=True, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=False)
    modalidad = Column(String(20), nullable=False)
    fecha_ingreso = Column(DateTime, nullable=False)
    fecha_salida = Column(DateTime, nullable=True)
    monto_pagado = Column(Integer, nullable=True)
    activa = Column(Boolean, default=True, nullable=False)
    
class Suscripcion(Base):
    __tablename__ = "suscripciones"
    
    id = Column(Integer, primary_key=True, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=False)
    fecha_inicio = Column(DateTime, nullable=False)
    fecha_fin = Column(DateTime, nullable=False)
    tarifa_pago = Column(Integer, nullable=False)