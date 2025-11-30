# admin.py
import os, requests, functools
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "clave-super-secreta-flask-admin"

FASTAPI_URL = "http://127.0.0.1:8000"

# ---------- helpers -------------------------------------------------
def login_required(admin_only=False):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            if "user" not in session:
                flash("Debes iniciar sesión", "warning")
                return redirect(url_for("login"))
            if admin_only and session["user"]["rol"] != "admin":
                flash("Sin permisos", "danger")
                return redirect(url_for("index"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator

# ---------- rutas ---------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usr = request.form["usuario"]
        pwd = request.form["password"]
        if usr == "admin" and pwd == "admin":
            session["user"] = {"nombre": "Administrador", "rol": "admin"}
            return redirect(url_for("listar_usuarios"))
        if usr == "user" and pwd == "user":
            session["user"] = {"nombre": "Usuario Normal", "rol": "user"}
            return redirect(url_for("index"))
        flash("Credenciales inválidas", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Sesión cerrada", "info")
    return redirect(url_for("index"))

@app.route("/usuarios")
@login_required()
def listar_usuarios():
    r = requests.get(f"{FASTAPI_URL}/usuarios/")
    if r.status_code != 200:
        flash("Error al obtener usuarios", "danger")
        return redirect(url_for("index"))
    usuarios = r.json()
    return render_template("usuarios.html", usuarios=usuarios)

@app.route("/usuarios/<int:uid>/delete", methods=["POST"])
@login_required(admin_only=True)
def eliminar_usuario(uid):
    r = requests.delete(f"{FASTAPI_URL}/usuarios/{uid}")
    if r.status_code == 404:
        flash("Usuario no encontrado", "warning")
    elif r.status_code != 200:
        flash("Error al borrar", "danger")
    else:
        flash("Usuario eliminado", "success")
    return redirect(url_for("listar_usuarios"))

# ---------- arranque ----------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)