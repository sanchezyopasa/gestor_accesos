from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List # <--- ¡IMPORTACIÓN NECESARIA para el GET!
# Importamos BaseModel de Pydantic (No es estrictamente necesario aquí si no la usas)
from pydantic import BaseModel 
# Importamos el esquema de creación y el nuevo esquema de lectura
from schemas import UserCreateFull, UserReadFull # <--- USAR ESTE NOMBRE Y AÑADIR UserReadFull

# Importaciones de tu proyecto
from database import SessionLocal, engine, Base
import crud
import models # Asegúrate de importar models si lo necesitas en el CRUD o para las relaciones

# Crear tablas en la base de datos
Base.metadata.create_all(bind=engine)


app = FastAPI(title="Gestor de Accesos", description="API para gestionar usuarios y accesos", version="1.0")

# Dependencia para obtener la sesión de base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"mensaje": "Servidor FastAPI funcionando correctamente"}

# -----------------------------------------------------------------------
# 1. ENDPOINT PRINCIPAL PARA POWER AUTOMATE (RECIBE EL JSON COMPLEJO)
# -----------------------------------------------------------------------
@app.post("/forms/receive/")
# Usar el esquema que tiene las listas:
def receive_form_data(data: UserCreateFull, db: Session = Depends(get_db)): 
    # Aquí data.inventario funcionará
    
    # 1. Crear el Usuario CORE
    nuevo_usuario = crud.crear_usuario(db, data.nombre, data.correo, data.estado, data.cargo)

    # 2. Guardar el Inventario (Lógica Descomentada y Completa)
    # Debes asegurarte de que crud.crear_inventario reciba el usuario_id
    for activo in data.inventario:
        crud.crear_inventario(
            db, 
            tipo_activo=activo.tipo_activo, 
            serial=activo.serial, 
            marca=activo.marca,
            usuario_id=nuevo_usuario.id # <--- Clave para la relación
        )

    # 3. Guardar los Aplicativos (Lógica Descomentada y Completa)
    # Debes asegurarte de que crud.otorgar_acceso reciba el usuario_id
    for app_access in data.aplicativos:
        crud.otorgar_acceso(
            db, 
            nombre=app_access.nombre, 
            nivel=app_access.nivel,
            usuario_id=nuevo_usuario.id # <--- Clave para la relación
        )
        
    return {"mensaje": "Usuario y sus recursos creados exitosamente", "usuario_id": nuevo_usuario.id}
# -----------------------------------------------------------------------


# Endpoint auxiliar (Deprecated)
@app.post("/usuarios/")
def crear_usuario_deprecated(nombre: str, correo: str, estado: str, cargo: str, db: Session = Depends(get_db)):
    # Este se mantiene por si lo usas con una herramienta diferente.
    # return 
    iduser = crud.crear_usuario(db, nombre, correo, estado, cargo)

    
    crud.crear_aplicativo(db, 'spex')  # solo nombre


# -----------------------------------------------------------------------
# 2. ENDPOINT DE LECTURA (GET) - Ahora usa el response_model correcto
# -----------------------------------------------------------------------
@app.get("/usuarios/", response_model=List[UserReadFull]) # <--- Uso de List y UserReadFull
def listar_usuarios(db: Session = Depends(get_db)):
    """Devuelve la lista completa de usuarios con sus relaciones anidadas."""
    # Asegúrate de que crud.obtener_usuarios está implementado correctamente en crud.py
    return crud.obtener_usuarios(db)


@app.delete("/usuarios/{usuario_id}")
def eliminar_usuario(usuario_id: int, db: Session = Depends(get_db)):
    usuario = crud.eliminar_usuario(db, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"mensaje": "Usuario eliminado"}