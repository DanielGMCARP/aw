import socket
import json

print("==============================")
print(" Sistema de Satélites Daniel y Dario")
print("==============================")

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.connect(("localhost", 5000))

def enviar(comando, parametros=None):
    if parametros is None:
        parametros = {}
    data = {"comando": comando, "parametros": parametros}
    servidor.sendall(json.dumps(data).encode())
    resp = servidor.recv(65536).decode()
    try:
        return json.loads(resp)
    except:
        return {"exito": False, "error": "Respuesta inválida"}

while True:
    print("\n¿Qué querés hacer?")
    print("1) Crear satélite")
    print("2) Crear misión")
    print("3) Ver satélites")
    print("4) Ver misiones")
    print("5) Crear sensor")
    print("6) Ver sensores")
    print("7) Ver telemetría")
    print("8) Activar/Desactivar satélite")
    print("9) Asignar sensor a satélite")
    print("10) Gestionar misiones")
    print("11) Salir")

    try:
        op = int(input("Opción: "))
    except:
        print("Elegí un número del 1 al 11")
        continue

    if op == 1:
        nombre = input("Nombre del satélite: ").strip()
        print("Tipo (1..5 o nombre): 1-observacion 2-comunicaciones 3-navegacion 4-cientifico 5-militar")
        tipo = input("Tipo: ").strip().lower()
        try:
            orbita = float(input("Altura de órbita (km): ").strip())
        except:
            orbita = 400.0
        fecha = input("Fecha de lanzamiento (YYYY-MM-DD o Enter): ").strip()
        fecha_iso = fecha + "T00:00:00" if fecha else None
        r = enviar("crear_satelite", {"nombre": nombre, "tipo": tipo, "orbita_altura": orbita, "fecha_lanzamiento": fecha_iso})
        print(r)

    elif op == 2:
        nombre = input("Nombre de la misión: ").strip()
        objetivo = input("Objetivo: ").strip()
        zona = input("Zona: ").strip()
        try:
            dur = int(input("Duración en horas (número): ").strip())
        except:
            dur = 0
        prioridad = input("Prioridad (baja, media, alta, critica): ").strip().lower()
        desc = input("Descripción corta (opcional): ").strip()
        r = enviar("crear_mision", {"nombre": nombre, "descripcion": desc, "prioridad": prioridad, "objetivo": objetivo, "zona": zona, "duracion": dur})
        print(r)

    elif op == 3:
        estado = input("Filtrar por estado (o Enter): ").strip().lower()
        tipo = input("Filtrar por tipo (o Enter): ").strip().lower()
        p = {}
        if estado:
            p["estado"] = estado
        if tipo:
            p["tipo"] = tipo
        r = enviar("listar_satelites", p)
        if r.get("exito"):
            print("Satélites:")
            for i, s in enumerate(r.get("satelites", []), 1):
                print(f"{i}) {s.get('nombre')} - {s.get('tipo')} - {s.get('estado')} - id:{s.get('id')}")
            print("Total:", r.get("total", 0))
        else:
            print("Error:", r.get("error"))

    elif op == 4:
        estado = input("Filtrar por estado (o Enter): ").strip().lower()
        prioridad = input("Filtrar por prioridad (o Enter): ").strip().lower()
        p = {}
        if estado:
            p["estado"] = estado
        if prioridad:
            p["prioridad"] = prioridad
        r = enviar("listar_misiones", p)
        if r.get("exito"):
            print("Misiones:")
            for i, m in enumerate(r.get("misiones", []), 1):
                print(f"{i}) {m.get('nombre')} - {m.get('estado')} - {m.get('prioridad')} - id:{m.get('id')}")
            print("Total:", r.get("total", 0))
        else:
            print("Error:", r.get("error"))

    elif op == 5:
        nombre = input("Nombre del sensor: ").strip()
        tipo = input("Tipo (camara_visible, camara_infrarroja, radar, gps, espectrometro, magnetometro, termometro): ").strip().lower()
        try:
            prec = float(input("Precisión (0 a 1): ").strip())
        except:
            prec = 0.95
        r = enviar("crear_sensor", {"nombre": nombre, "tipo": tipo, "precision": prec})
        print(r)

    elif op == 6:
        estado = input("Filtrar por estado (o Enter): ").strip().lower()
        tipo = input("Filtrar por tipo (o Enter): ").strip().lower()
        p = {}
        if estado:
            p["estado"] = estado
        if tipo:
            p["tipo"] = tipo
        r = enviar("listar_sensores", p)
        if r.get("exito"):
            print("Sensores:")
            for i, s in enumerate(r.get("sensores", []), 1):
                print(f"{i}) {s.get('nombre')} - {s.get('tipo')} - {s.get('estado')} - sat:{s.get('satelite_id')} - id:{s.get('id')}")
            print("Total:", r.get("total", 0))
        else:
            print("Error:", r.get("error"))

    elif op == 7:
        sid = input("ID de satélite (o Enter para todos): ").strip()
        try:
            lim = int(input("Límite (por ej. 100): ").strip())
        except:
            lim = 100
        p = {"limite": lim}
        if sid:
            p["satelite_id"] = sid
        r = enviar("listar_telemetria", p)
        if r.get("exito"):
            print("Telemetría:")
            for t in r.get("telemetria", []):
                print(f"{t.get('timestamp')} - {t.get('satelite_id')} - {t.get('tipo_dato')}: {t.get('valor')} {t.get('unidad','')}")
            print("Total:", r.get("total", 0))
        else:
            print("Error:", r.get("error"))

    elif op == 8:
        r = enviar("listar_satelites", {})
        sats = r.get("satelites", []) if r.get("exito") else []
        if not sats:
            print("No hay satélites")
        else:
            for i, s in enumerate(sats, 1):
                print(f"{i}) {s.get('nombre')} - {s.get('estado')} - id:{s.get('id')}")
            try:
                i = int(input("Elegí uno: "))
                acc = input("Acción (a=activar, d=desactivar): ").strip().lower()
                id_sel = sats[i-1].get("id")
                if acc == 'a':
                    print(enviar("activar_satelite", {"satelite_id": id_sel}))
                else:
                    print(enviar("desactivar_satelite", {"satelite_id": id_sel}))
            except:
                print("Opción inválida")

    elif op == 9:
        rs = enviar("listar_sensores", {})
        rl = enviar("listar_satelites", {})
        sens = rs.get("sensores", []) if rs.get("exito") else []
        sats = rl.get("satelites", []) if rl.get("exito") else []
        if not sens or not sats:
            print("Faltan sensores o satélites")
        else:
            print("Sensores:")
            for i, s in enumerate(sens, 1):
                print(f"{i}) {s.get('nombre')} - id:{s.get('id')}")
            print("Satélites:")
            for j, s in enumerate(sats, 1):
                print(f"{j}) {s.get('nombre')} - id:{s.get('id')}")
            try:
                i = int(input("Elegí sensor: "))
                j = int(input("Elegí satélite: "))
                print(enviar("asignar_sensor", {"sensor_id": sens[i-1].get('id'), "satelite_id": sats[j-1].get('id')}))
            except:
                print("Opción inválida")

    elif op == 10:
        print("\n=== GESTIÓN DE MISIONES ===")
        print("1) Iniciar misión")
        print("2) Completar misión")
        print("3) Cancelar misión")
        print("4) Marcar como fallida")
        print("5) Asignar satélite a misión")
        print("6) Volver al menú principal")
        
        try:
            sub_op = int(input("Opción de gestión: "))
        except:
            print("Opción inválida")
            continue
            
        if sub_op == 1:  # Iniciar misión
            r = enviar("listar_misiones", {"estado": "pendiente"})
            if r.get("exito") and r.get("misiones"):
                print("Misiones pendientes:")
                for i, m in enumerate(r.get("misiones", []), 1):
                    print(f"{i}) {m.get('nombre')} - {m.get('objetivo')} - id:{m.get('id')}")
                try:
                    i = int(input("Elegí misión a iniciar: ")) - 1
                    if 0 <= i < len(r.get("misiones", [])):
                        mision_id = r.get("misiones", [])[i].get("id")
                        print(enviar("iniciar_mision", {"mision_id": mision_id}))
                    else:
                        print("Índice inválido")
                except:
                    print("Opción inválida")
            else:
                print("No hay misiones pendientes")
                
        elif sub_op == 2:  # Completar misión
            r = enviar("listar_misiones", {"estado": "en_curso"})
            if r.get("exito") and r.get("misiones"):
                print("Misiones en curso:")
                for i, m in enumerate(r.get("misiones", []), 1):
                    print(f"{i}) {m.get('nombre')} - {m.get('objetivo')} - id:{m.get('id')}")
                try:
                    i = int(input("Elegí misión a completar: ")) - 1
                    if 0 <= i < len(r.get("misiones", [])):
                        mision_id = r.get("misiones", [])[i].get("id")
                        print(enviar("completar_mision", {"mision_id": mision_id}))
                    else:
                        print("Índice inválido")
                except:
                    print("Opción inválida")
            else:
                print("No hay misiones en curso")
                
        elif sub_op == 3:  # Cancelar misión
            r = enviar("listar_misiones", {"estado": "pendiente"})
            if r.get("exito") and r.get("misiones"):
                print("Misiones pendientes:")
                for i, m in enumerate(r.get("misiones", []), 1):
                    print(f"{i}) {m.get('nombre')} - {m.get('objetivo')} - id:{m.get('id')}")
                try:
                    i = int(input("Elegí misión a cancelar: ")) - 1
                    if 0 <= i < len(r.get("misiones", [])):
                        mision_id = r.get("misiones", [])[i].get("id")
                        motivo = input("Motivo de cancelación: ").strip()
                        print(enviar("cancelar_mision", {"mision_id": mision_id, "motivo": motivo}))
                    else:
                        print("Índice inválido")
                except:
                    print("Opción inválida")
            else:
                print("No hay misiones pendientes")
                
        elif sub_op == 4:  # Marcar como fallida
            r = enviar("listar_misiones", {"estado": "en_curso"})
            if r.get("exito") and r.get("misiones"):
                print("Misiones en curso:")
                for i, m in enumerate(r.get("misiones", []), 1):
                    print(f"{i}) {m.get('nombre')} - {m.get('objetivo')} - id:{m.get('id')}")
                try:
                    i = int(input("Elegí misión a marcar como fallida: ")) - 1
                    if 0 <= i < len(r.get("misiones", [])):
                        mision_id = r.get("misiones", [])[i].get("id")
                        motivo = input("Motivo del fallo: ").strip()
                        print(enviar("marcar_mision_fallida", {"mision_id": mision_id, "motivo": motivo}))
                    else:
                        print("Índice inválido")
                except:
                    print("Opción inválida")
            else:
                print("No hay misiones en curso")
                
        elif sub_op == 5:  # Asignar satélite a misión
            r_m = enviar("listar_misiones", {"estado": "pendiente"})
            r_s = enviar("listar_satelites", {"estado": "operativo"})
            if r_m.get("exito") and r_s.get("exito") and r_m.get("misiones") and r_s.get("satelites"):
                print("Misiones pendientes:")
                for i, m in enumerate(r_m.get("misiones", []), 1):
                    print(f"{i}) {m.get('nombre')} - {m.get('objetivo')} - id:{m.get('id')}")
                print("Satélites operativos:")
                for j, s in enumerate(r_s.get("satelites", []), 1):
                    print(f"{j}) {s.get('nombre')} - {s.get('tipo')} - id:{s.get('id')}")
                try:
                    i = int(input("Elegí misión: ")) - 1
                    j = int(input("Elegí satélite: ")) - 1
                    if 0 <= i < len(r_m.get("misiones", [])) and 0 <= j < len(r_s.get("satelites", [])):
                        mision_id = r_m.get("misiones", [])[i].get("id")
                        satelite_id = r_s.get("satelites", [])[j].get("id")
                        print(enviar("asignar_mision", {"mision_id": mision_id, "satelite_id": satelite_id}))
                    else:
                        print("Índice inválido")
                except:
                    print("Opción inválida")
            else:
                print("No hay misiones pendientes o satélites operativos")
                
        elif sub_op == 6:  # Volver
            continue
        else:
            print("Opción inválida")

    elif op == 11:
        print("Chau!")
        servidor.close()
        break

    else:
        print("Elegí un número del 1 al 11")
