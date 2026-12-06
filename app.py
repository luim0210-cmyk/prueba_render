from flask import Flask, render_template, request
import sqlite3
from pathlib import Path

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "mascotas.db"

# Conectar con la base de datos
def conectar():
    return sqlite3.connect(DATABASE)

# Crear la base de datos y registrar mascotas
def crear_base_datos():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mascotas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            especie TEXT,
            edad INTEGER
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM mascotas")
    cantidad = cursor.fetchone()[0]

    if cantidad == 0:
        mascotas = [
            ("Luz", "Perro", 3),
            ("Max", "Gato", 7),
            ("Lina", "Perro", 6),
            ("Toby", "Perro", 2),
            ("Lucas", "Conejo", 4),
            ("Nina", "Gato", 8),
            ("Leo", "Perro", 9)
        ]

        cursor.executemany("""
            INSERT INTO mascotas (nombre, especie, edad)
            VALUES (?, ?, ?)
        """, mascotas)

    conexion.commit()
    conexion.close()

# Página principal y búsquedas
@app.route("/", methods=["GET"])
def inicio():

    conexion = conectar()
    cursor = conexion.cursor()

    busqueda = request.args.get("busqueda", "todas")

    mascotas = []

    if busqueda == "perros":
        cursor.execute(
            "SELECT * FROM mascotas WHERE especie = ?",
            ("Perro",)
        )

    elif busqueda == "letra":
        cursor.execute(
            "SELECT * FROM mascotas WHERE nombre LIKE ?",
            ("L%",)
        )

    elif busqueda == "edad":
        cursor.execute(
            "SELECT * FROM mascotas WHERE edad > ?",
            (5,)
        )

    else:
        cursor.execute("SELECT * FROM mascotas")

    mascotas = cursor.fetchall()

    conexion.close()

    return render_template(
        "index.html",
        mascotas=mascotas,
        busqueda=busqueda
    )

# Ejecutar la aplicación
crear_base_datos()

if __name__ == "__main__":
    app.run(debug=True)