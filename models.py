from sqlalchemy import Column, Integer, String, ForeignKey, DateTime,Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
# Asume que 'Base' está definido en tu archivo database.py

# Cambiar: from .database import Base 
# A:
from database import Base

# ----------------------------------------------------
# 1. MODELO USUARIO (Actualizado con relaciones)
# ----------------------------------------------------
class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    correo = Column(String, unique=True, index=True)
    cargo = Column(String)
    estado = Column(String)

    inventario = relationship("Inventario", back_populates="usuario")
    accesos_otorgados = relationship("Acceso", back_populates="usuario")


class Inventario(Base):
    __tablename__ = "inventario"

    id = Column(Integer, primary_key=True, index=True)
    tipo_activo = Column(String(50), index=True)
    serial = Column(String(100), unique=True, index=True)
    marca = Column(String(50))
    custodio_id = Column(Integer, ForeignKey("usuarios.id"))

    usuario = relationship("Usuario", back_populates="inventario")
    
    # Clave Foránea: ID del usuario que tiene el activo
    custodio_id = Column(Integer, ForeignKey("usuarios.id"))
    
    # Relación de vuelta para acceder al custodio desde el inventario
    
    usuario = relationship("Usuario", back_populates="inventario")



# ----------------------------------------------------
# 3. MODELO APLICATIVO (Catálogo de Aplicaciones)
# ----------------------------------------------------
class Aplicativo(Base):
    __tablename__ = "aplicativos"
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, index=True)  # Ej: "SAP", "SharePoint"
    descripcion = Column(String(50))
   

    
    # Relación con la tabla intermedia de accesos
    usuarios_con_acceso = relationship("Acceso", back_populates="aplicacion")


# ----------------------------------------------------
# 4. TABLA INTERMEDIA ACCESO (Relación Muchos a Muchos)
# ----------------------------------------------------
class Acceso(Base):
    __tablename__ = "accesos"
    
    # Claves Primarias Compuestas:
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), primary_key=True)
    aplicativo_id = Column(Integer, ForeignKey("aplicativos.id"), primary_key=True)
    
    nivel = Column(String(50), default="Básico") 
    fecha_solicitud = Column(DateTime, default=datetime.utcnow)
    
    # Relaciones:
    usuario = relationship("Usuario", back_populates="accesos_otorgados")
    aplicacion = relationship("Aplicativo", back_populates="usuarios_con_acceso")