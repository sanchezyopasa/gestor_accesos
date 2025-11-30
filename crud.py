from sqlalchemy.orm import Session, joinedload
import models

# --------------------------------------------------------------------
# --- 1. CRUD BÁSICO DE USUARIO ---
# --------------------------------------------------------------------
def crear_usuario(db: Session, nombre: str, correo: str, estado: str, cargo: str):
    db_usuario = models.Usuario(nombre=nombre, correo=correo, estado=estado, cargo=cargo)
    db.add(db_usuario)
    db.commit()
    db.refresh(db_usuario)
    return db_usuario

def obtener_usuarios(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Usuario).options(
        joinedload(models.Usuario.inventario),
        joinedload(models.Usuario.accesos_otorgados)
    ).offset(skip).limit(limit).all()

def eliminar_usuario(db: Session, usuario_id: int):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    if usuario:
        db.delete(usuario)
        db.commit()
    return usuario

# --------------------------------------------------------------------
# --- 2. CRUD DE INVENTARIO ---
# --------------------------------------------------------------------
def crear_inventario(db: Session, tipo_activo: str, serial: str, marca: str, usuario_id: int):
    activo = models.Inventario(
        tipo_activo=tipo_activo,
        serial=serial,
        marca=marca,
        custodio_id=usuario_id
    )
    db.add(activo)
    db.commit()
    db.refresh(activo)
    return activo

# --------------------------------------------------------------------
# --- 3. CRUD DE APLICATIVOS/ACCESOS ---
# --------------------------------------------------------------------
def obtener_aplicativo_por_nombre(db: Session, nombre: str):
    return db.query(models.Aplicativo).filter(models.Aplicativo.nombre == nombre).first()

def crear_aplicativo(db: Session, nombre: str, descripcion: str = None):
    aplicativo = models.Aplicativo(
        nombre=nombre,
        descripcion=descripcion or f"Aplicativo {nombre}"
    )
    db.add(aplicativo)
    db.commit()
    db.refresh(aplicativo)
    return aplicativo

def otorgar_acceso(db: Session, usuario_id: int, nombre: str, nivel: str):
    aplicativo = obtener_aplicativo_por_nombre(db, nombre)
    if not aplicativo:
        aplicativo = crear_aplicativo(db, nombre)

    acceso = models.Acceso(
        usuario_id=usuario_id,
        aplicativo_id=aplicativo.id,
        nivel=nivel
    )
    db.add(acceso)
    db.commit()
    db.refresh(acceso)
    return acceso