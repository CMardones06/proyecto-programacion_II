from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from .database import Base

class Vehiculo(Base):
    __tablename__ = "vehiculos"
    
    id = Column(Integer, primary_key=True, index=True)
    patente = Column(String(10), unique=True, nullable=False)
    nombre_responsable = Column(String(100), nullable=False)
    contacto_responsable = Column(String(50), nullable=False)
    estadias = relationship("Estadia", back_populates="vehiculo")
 
    suscripciones = relationship("Suscripcion", back_populates="vehiculo")
    pagos = relationship("Pago", back_populates="vehiculo")
    
class Estadia(Base):
    __tablename__ = "estadias"
    
    id = Column(Integer, primary_key=True, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=False)
    modalidad = Column(String(20), nullable=False)
    fecha_ingreso = Column(DateTime, nullable=False)
    fecha_salida = Column(DateTime, nullable=True)
    monto_pagado = Column(Integer, nullable=True)
    activa = Column(Boolean, default=True, nullable=False)
   
    vehiculo = relationship("Vehiculo", back_populates="estadias")
    pagos = relationship("Pago", back_populates="estadia")
    
class Suscripcion(Base):
    __tablename__ = "suscripciones"
    
    id = Column(Integer, primary_key=True, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=False)
    fecha_inicio = Column(DateTime, nullable=False)
    fecha_fin = Column(DateTime, nullable=False)
    tarifa_pago = Column(Integer, nullable=False)
   
    vehiculo = relationship("Vehiculo", back_populates="suscripciones")
    pagos = relationship("Pago", back_populates="suscripcion")
    
class Pago(Base):
    __tablename__ = "pagos"
    
    __table_args__ = (
        CheckConstraint(
            "(estadia_id IS NOT NULL AND suscripcion_id IS NULL) OR "
            "(estadia_id IS NULL AND suscripcion_id IS NOT NULL)",
            name="check_pago_origen"
        ),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=False)
    estadia_id = Column(Integer, ForeignKey("estadias.id"), nullable=True)
    suscripcion_id = Column(Integer, ForeignKey("suscripciones.id"), nullable=True)
    monto = Column(Integer, nullable=False)
    modalidad = Column(String(20), nullable=False)
    fecha_registro = Column(DateTime, nullable=False)
    concepto = Column(String(100), nullable=False)
   
    vehiculo = relationship("Vehiculo", back_populates="pagos")
    estadia = relationship("Estadia", back_populates="pagos")
    suscripcion = relationship("Suscripcion", back_populates="pagos")