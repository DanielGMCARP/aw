import sqlite3
import socket
import os

class ConexionBD:
    
    def __init__(self, db_path="satelites.db"):
        self.db_path = db_path
    
    def obtener_conexion(self):
        return sqlite3.connect(self.db_path)
    
    def ejecutar_query(self, query, parametros=()):
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute(query, parametros)
        resultados = cursor.fetchall()
        conn.close()
        return resultados
    
    def ejecutar_comando(self, query, parametros=()):
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.execute(query, parametros)
        conn.commit()
        conn.close()
    
    def ejecutar_script(self, script_sql):
        conn = self.obtener_conexion()
        cursor = conn.cursor()
        cursor.executescript(script_sql)
        conn.commit()
        conn.close()
    
    def crear_tablas(self):
        ruta_sql = os.path.join(os.path.dirname(__file__), "practica_04.sql")
        if os.path.exists(ruta_sql):
            with open(ruta_sql, "r", encoding="utf-8") as f:
                contenido = f.read()
            self.ejecutar_script(contenido)
            return
        queries = [
            """CREATE TABLE IF NOT EXISTS satelites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                estado TEXT DEFAULT 'activo',
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            """CREATE TABLE IF NOT EXISTS sensores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                satelite_id INTEGER,
                tipo TEXT NOT NULL,
                estado TEXT DEFAULT 'activo',
                FOREIGN KEY (satelite_id) REFERENCES satelites (id)
            )""",
            """CREATE TABLE IF NOT EXISTS misiones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                estado TEXT DEFAULT 'pendiente',
                fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )"""
        ]
        for query in queries:
            self.ejecutar_comando(query)


class ConexionRed:
    
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.socket = None
    
    def iniciar_servidor(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.bind((self.host, self.port))
            self.socket.listen(5)
            return True
        except Exception as e:
            print(f"Error iniciando servidor: {e}")
            return False
    
    def aceptar_conexion(self):
        if not self.socket:
            return None
        
        try:
            cliente, direccion = self.socket.accept()
            return cliente
        except Exception as e:
            print(f"Error aceptando conexión: {e}")
            return None
    
    def cerrar_servidor(self):
        if self.socket:
            self.socket.close()
            self.socket = None


if __name__ == "__main__":
    print("Probando conexión BD...")
    bd = ConexionBD()
    bd.crear_tablas()
    print("Tablas creadas")
    
    print("Probando conexión red...")
    red = ConexionRed('localhost', 5000)
    if red.iniciar_servidor():
        print("Servidor iniciado")
        red.cerrar_servidor()
        print("Servidor cerrado")
