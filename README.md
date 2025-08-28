# Sistema de Gestión de Satélites (Práctica 04)

Trabajo práctico con arquitectura cliente-servidor usando Python, sockets TCP y SQLite. Permite manejar satélites, misiones, sensores y telemetría con mensajes JSON.

## Requisitos
- Python 3
- SQLite (incluido en Python via sqlite3)

## Cómo ejecutar
1) Crear/actualizar la base de datos:
```bash
python -c "import sqlite3, pathlib; c=sqlite3.connect('satelites.db'); c.executescript(pathlib.Path('practica_04.sql').read_text(encoding='utf-8')); c.commit(); c.close(); print('BD lista')"
```
2) Iniciar servidor (ventana 1):
```bash
python servidorApp.py
```
3) Iniciar cliente (ventana 2):
```bash
python cliente.py
```

## Comandos principales (desde el cliente)
- Crear y listar satélites (con filtros por estado/tipo)
- Crear y listar misiones (con filtros por estado/prioridad)
- Crear y listar sensores (con filtros por estado/tipo)
- Activar/Desactivar satélite
- Ver telemetría

## Notas
- Los datos se guardan en `satelites.db`.
- La información se envía en JSON por TCP.
- Código simple y orientado a la práctica de la materia.
