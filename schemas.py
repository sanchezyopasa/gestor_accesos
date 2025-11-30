from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional

# ==========================================================
# ESQUEMAS DE CREACIÓN (CREATE SCHEMAS)
# Usados por el endpoint POST /forms/receive/
# ==========================================================

# --- 1. Esquema para Inventario (Activos) ---
class InventarioCreate(BaseModel):
    tipo_activo: str  # Ej: 'Portatil' o 'Celular'
    serial: str
    marca: Optional[str] = None  # Optional permite que no sea obligatorio en el JSON

# --- 2. Esquema para Aplicativos (Accesos) ---
class AplicativoAccess(BaseModel):
    nombre: str
    nivel: Optional[str] = "Básico"

# --- 3. Esquema Principal (UserCreateFull) ---
class UserCreateFull(BaseModel):
    nombre: str
    correo: str
    estado: str
    cargo: str

    # Listas de esquemas de creación
    inventario: List[InventarioCreate] = Field(default_factory=list)
    aplicativos: List[AplicativoAccess] = Field(default_factory=list)

    class Config:
        from_attributes = True

# ==========================================================
# ESQUEMAS DE LECTURA (READ SCHEMAS) - ¡NECESARIO PARA EL GET!
# Usados por el endpoint GET /usuarios/
# ==========================================================

# --- 4. Esquemas de Lectura para Relaciones ---

class InventarioRead(BaseModel):
    id: int
    tipo_activo: str
    serial: str
    marca: Optional[str] = None

    class Config:
        from_attributes = True

class AplicativoNested(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None

    class Config:
        from_attributes = True

class AccesoRead(BaseModel):
    aplicativo: AplicativoNested
    nivel: Optional[str] = "Básico"
    fecha_solicitud: datetime

    class Config:
        from_attributes = True

# --- 5. Esquema de Lectura Completo para el Usuario ---

class UserReadFull(BaseModel):
    id: int
    nombre: str
    correo: str
    estado: str
    cargo: str

    inventario: List[InventarioRead] = Field(default_factory=list)
    accesos_otorgados: List[AccesoRead] = Field(default_factory=list)

    class Config:
        from_attributes = True