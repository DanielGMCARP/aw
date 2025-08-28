import json, threading, time
from datetime import datetime

from conexion import ConexionRed, ConexionBD
from satelite import GestorSatelites, TipoSatelite, EstadoSatelite
from sensor import GestorSensores, TipoSensor, EstadoSensor
from mision import GestorMisiones, PrioridadMision, EstadoMision


class ServidorApp:
    
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.conexion_red = ConexionRed(host, port)
        self.conexion_bd = ConexionBD()
        
        self.gestor_satelites = GestorSatelites()
        self.gestor_sensores = GestorSensores()
        self.gestor_misiones = GestorMisiones()
        
        self.logger = None
        
        self.ejecutando = False
        self.clientes_conectados = []
        
        self.comandos = {
            'estado': self._comando_estado,
            'crear_satelite': self._comando_crear_satelite,
            'listar_satelites': self._comando_listar_satelites,
            'crear_sensor': self._comando_crear_sensor,
            'listar_sensores': self._comando_listar_sensores,
            'crear_mision': self._comando_crear_mision,
            'listar_misiones': self._comando_listar_misiones,
            'activar_satelite': self._comando_activar_satelite,
            'desactivar_satelite': self._comando_desactivar_satelite,
            'asignar_mision': self._comando_asignar_mision,
            'asignar_sensor': self._comando_asignar_sensor,
            'modificar_mision': self._comando_modificar_mision,
            'iniciar_mision': self._comando_iniciar_mision,
            'completar_mision': self._comando_completar_mision,
            'cancelar_mision': self._comando_cancelar_mision,
            'marcar_mision_fallida': self._comando_marcar_mision_fallida,
            'estado_salud': self._comando_estado_salud,
            'listar_telemetria': self._comando_listar_telemetria,
            'ayuda': self._comando_ayuda
        }
    
    def iniciar(self):
        try:
            self.conexion_bd.crear_tablas()
            
            if not self.conexion_red.iniciar_servidor():
                return False
            
            self.ejecutando = True
            print(f"Servidor iniciado en {self.host}:{self.port}")
            
            hilo_principal = threading.Thread(target=self._aceptar_conexiones)
            hilo_principal.daemon = True
            hilo_principal.start()
            
            hilo_operaciones = threading.Thread(target=self._operaciones_periodicas)
            hilo_operaciones.daemon = True
            hilo_operaciones.start()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error al iniciar servidor: {e}")
            return False
    
    def _aceptar_conexiones(self):
        while self.ejecutando:
            try:
                cliente = self.conexion_red.aceptar_conexion()
                if cliente:
                    hilo_cliente = threading.Thread(
                        target=self._manejar_cliente,
                        args=(cliente,)
                    )
                    hilo_cliente.daemon = True
                    hilo_cliente.start()
                    
                    self.clientes_conectados.append(cliente)
                    
            except Exception as e:
                pass
    
    def _manejar_cliente(self, cliente):
        try:
            while self.ejecutando:
                datos = cliente.recv(1024)
                if not datos:
                    break
                
                try:
                    mensaje = json.loads(datos.decode('utf-8'))
                    respuesta = self._procesar_mensaje(mensaje)
                    cliente.send(json.dumps(respuesta).encode('utf-8'))
                    
                except json.JSONDecodeError:
                    respuesta = {"error": "Formato JSON inválido"}
                    cliente.send(json.dumps(respuesta).encode('utf-8'))
                    
        except Exception:
            pass
        
        finally:
            try:
                cliente.close()
                if cliente in self.clientes_conectados:
                    self.clientes_conectados.remove(cliente)
            except:
                pass
    
    def _procesar_mensaje(self, mensaje):
        try:
            comando = mensaje.get('comando', '').lower()
            parametros = mensaje.get('parametros', {})
            
            if comando in self.comandos:
                return self.comandos[comando](parametros)
            else:
                return {"error": f"Comando '{comando}' no reconocido"}
                
        except Exception as e:
            
            return {"error": f"Error interno: {str(e)}"}
    
    def _operaciones_periodicas(self):
        while self.ejecutando:
            try:
                self._actualizar_estado_satelites()
                self._limpiar_datos_antiguos()
                
                time.sleep(60)
                
            except Exception:
                time.sleep(60)
    
    def _actualizar_estado_satelites(self):
        for satelite in self.gestor_satelites.satelites.values():
            if satelite.estado == EstadoSatelite.OPERATIVO:
                satelite.simular_operacion(1.0)
                try:
                    self.conexion_bd.ejecutar_comando(
                        "INSERT INTO telemetria (satelite_id, timestamp, tipo_dato, valor, unidad, calidad) VALUES (?,?,?,?,?,?)",
                        (satelite.id, datetime.now().isoformat(), 'bateria', str(satelite.bateria_nivel), 'porcentaje', 1.0)
                    )
                    self.conexion_bd.ejecutar_comando(
                        "INSERT INTO telemetria (satelite_id, timestamp, tipo_dato, valor, unidad, calidad) VALUES (?,?,?,?,?,?)",
                        (satelite.id, datetime.now().isoformat(), 'combustible', str(satelite.combustible_nivel), 'porcentaje', 1.0)
                    )
                    self.conexion_bd.ejecutar_comando(
                        "INSERT INTO telemetria (satelite_id, timestamp, tipo_dato, valor, unidad, calidad) VALUES (?,?,?,?,?,?)",
                        (satelite.id, datetime.now().isoformat(), 'temperatura', str(satelite.temperatura), 'celsius', 1.0)
                    )
                except Exception as e:
                    self.logger.error(f"Error registrando telemetría: {e}")
    
    def _limpiar_datos_antiguos(self):
        for sensor in self.gestor_sensores.sensores.values():
            sensor.limpiar_datos_antiguos(7)
    
    def _comando_estado(self, parametros):
        return {
            "estado": "operativo",
            "timestamp": datetime.now().isoformat(),
            "clientes_conectados": len(self.clientes_conectados),
            "satelites_total": len(self.gestor_satelites.satelites),
            "satelites_operativos": len(self.gestor_satelites.listar_satelites(EstadoSatelite.OPERATIVO)),
            "sensores_total": len(self.gestor_sensores.sensores),
            "sensores_activos": len(self.gestor_sensores.listar_sensores(EstadoSensor.ACTIVO)),
            "misiones_total": len(self.gestor_misiones.misiones),
            "misiones_en_curso": len(self.gestor_misiones.listar_misiones(EstadoMision.EN_CURSO))
        }
    
    def _comando_crear_satelite(self, parametros):
        nombre = parametros.get('nombre', '').strip()
        tipo_str = parametros.get('tipo', 'observacion').strip().lower()
        orbita_altura = float(parametros.get('orbita_altura', 400.0))
        fecha_lanzamiento_str = parametros.get('fecha_lanzamiento')
        
        # Permitir número sencillo 1..5 mapeado a tipos básicos
        mapa_numeros = {
            '1': 'observacion',
            '2': 'comunicaciones',
            '3': 'navegacion',
            '4': 'cientifico',
            '5': 'militar'
        }
        if tipo_str in mapa_numeros:
            tipo_str = mapa_numeros[tipo_str]
        
        tipos_validos = {getattr(TipoSatelite, attr) for attr in dir(TipoSatelite) if not attr.startswith('__')}
        if tipo_str not in tipos_validos:
            return {"exito": False, "error": f"Tipo inválido. Usá: {', '.join(sorted(list(tipos_validos)))} o números 1..5"}
        
        try:
            satelite = self.gestor_satelites.crear_satelite(nombre, tipo_str, orbita_altura)
            if fecha_lanzamiento_str:
                try:
                    satelite.fecha_lanzamiento = datetime.fromisoformat(fecha_lanzamiento_str)
                except ValueError:
                    pass # Ignorar si la fecha no es válida
            
            try:
                self.conexion_bd.ejecutar_comando(
                    "INSERT OR REPLACE INTO satelites (id, nombre, tipo, estado, orbita_altura, fecha_lanzamiento, bateria_nivel, combustible_nivel, temperatura) VALUES (?,?,?,?,?,?,?,?,?)",
                    (satelite.id, satelite.nombre, satelite.tipo, satelite.estado, satelite.orbita_altura, satelite.fecha_lanzamiento.isoformat() if satelite.fecha_lanzamiento else None, satelite.bateria_nivel, satelite.combustible_nivel, satelite.temperatura)
                )
            except Exception as e:
                self.logger.error(f"Persistencia satélite falló: {e}")
            return {"exito": True, "satelite_id": satelite.id, "mensaje": "Satélite creado"}
        except Exception as e:
            return {"exito": False, "error": str(e)}
    
    def _comando_listar_satelites(self, parametros):
        estado_str = parametros.get('estado', '')
        tipo_str = parametros.get('tipo', '')
        filtros = []
        valores = []
        if estado_str:
            filtros.append("estado = ?")
            valores.append(estado_str)
        if tipo_str:
            filtros.append("tipo = ?")
            valores.append(tipo_str)
        where_clause = f"WHERE {' AND '.join(filtros)}" if filtros else ""
        try:
            filas = self.conexion_bd.ejecutar_query(
                f"SELECT id, nombre, tipo, estado, orbita_altura, fecha_lanzamiento, bateria_nivel, combustible_nivel, temperatura FROM satelites {where_clause}",
                tuple(valores)
            )
            satelites = []
            for row in filas:
                satelites.append({
                    'id': row[0], 'nombre': row[1], 'tipo': row[2], 'estado': row[3],
                    'orbita_altura': row[4], 'fecha_lanzamiento': row[5],
                    'bateria_nivel': row[6], 'combustible_nivel': row[7], 'temperatura': row[8]
                })
            return {
                "exito": True,
                "satelites": satelites,
                "total": len(satelites)
            }
        except Exception as e:
            estado = None
            if estado_str:
                try:
                    estado = EstadoSatelite(estado_str)
                except:
                    pass
            satelites = self.gestor_satelites.listar_satelites(estado)
            return {
                "exito": True,
                "satelites": [sat.to_dict() for sat in satelites],
                "total": len(satelites)
            }
    
    def _comando_crear_sensor(self, parametros):
        nombre = parametros.get('nombre', '').strip()
        tipo_str = parametros.get('tipo', 'camara_visible').strip().lower()
        precision = float(parametros.get('precision', 0.95))
        
        tipos_validos = {
            getattr(TipoSensor, attr) for attr in dir(TipoSensor) if not attr.startswith('__')
        }
        if tipo_str not in tipos_validos:
            return {"exito": False, "error": f"Tipo de sensor inválido. Válidos: {sorted(list(tipos_validos))}"}
        if not (0.0 <= precision <= 1.0):
            return {"exito": False, "error": "La precisión debe estar entre 0 y 1"}
        
        try:
            sensor = self.gestor_sensores.crear_sensor(nombre, tipo_str, precision)
            try:
                self.conexion_bd.ejecutar_comando(
                    "INSERT OR REPLACE INTO sensores (id, nombre, tipo, precision, estado) VALUES (?,?,?,?,?)",
                    (sensor.id, sensor.nombre, sensor.tipo, sensor.precision, sensor.estado)
                )
            except Exception as e:
                self.logger.error(f"Persistencia sensor falló: {e}")
            return {"exito": True, "sensor_id": sensor.id, "mensaje": "Sensor creado exitosamente"}
        except Exception as e:
            return {"exito": False, "error": str(e)}
    
    def _comando_listar_sensores(self, parametros):
        estado_str = parametros.get('estado', '')
        tipo_str = parametros.get('tipo', '')
        filtros = []
        valores = []
        if estado_str:
            filtros.append("estado = ?")
            valores.append(estado_str)
        if tipo_str:
            filtros.append("tipo = ?")
            valores.append(tipo_str)
        where_clause = f"WHERE {' AND '.join(filtros)}" if filtros else ""
        try:
            filas = self.conexion_bd.ejecutar_query(
                f"SELECT id, nombre, tipo, estado, precision, satelite_id FROM sensores {where_clause}",
                tuple(valores)
            )
            sensores = []
            for row in filas:
                sensores.append({
                    'id': row[0], 'nombre': row[1], 'tipo': row[2], 'estado': row[3], 'precision': row[4], 'satelite_id': row[5]
                })
            return {
                "exito": True,
                "sensores": sensores,
                "total": len(sensores)
            }
        except Exception as e:
            estado = None
            if estado_str:
                try:
                    estado = EstadoSensor(estado_str)
                except:
                    pass
            sensores = self.gestor_sensores.listar_sensores(estado)
            return {
                "exito": True,
                "sensores": [sen.to_dict() for sen in sensores],
                "total": len(sensores)
            }
    
    def _comando_asignar_sensor(self, parametros):
        sensor_id = parametros.get('sensor_id', '')
        satelite_id = parametros.get('satelite_id', '')
        if not sensor_id or not satelite_id:
            return {"exito": False, "error": "sensor_id y satelite_id requeridos"}
        try:
            self.conexion_bd.ejecutar_comando(
                "UPDATE sensores SET satelite_id = ? WHERE id = ?",
                (satelite_id, sensor_id)
            )
            return {"exito": True, "mensaje": "Sensor asignado"}
        except Exception as e:
            return {"exito": False, "error": str(e)}
    
    def _comando_crear_mision(self, parametros):
        nombre = parametros.get('nombre', '').strip()
        descripcion = parametros.get('descripcion', '').strip()
        prioridad_str = parametros.get('prioridad', 'media').strip().lower()
        objetivo = parametros.get('objetivo', '').strip()
        zona = parametros.get('zona', '').strip()
        try:
            duracion = int(parametros.get('duracion', 0))
        except:
            duracion = 0
        
        prioridades_validas = {
            getattr(PrioridadMision, attr) for attr in dir(PrioridadMision) if not attr.startswith('__')
        }
        if prioridad_str not in prioridades_validas:
            return {"exito": False, "error": f"Prioridad inválida. Válidas: {sorted(list(prioridades_validas))}"}
        
        try:
            mision = self.gestor_misiones.crear_mision(nombre, "", objetivo, zona, duracion, EstadoMision.PENDIENTE, prioridad_str)
            mision.descripcion = descripcion or f"Objetivo: {objetivo}, Zona: {zona}, Duración: {duracion}h"
            try:
                self.conexion_bd.ejecutar_comando(
                    "INSERT OR REPLACE INTO misiones (id, nombre, descripcion, prioridad, estado, parametros) VALUES (?,?,?,?,?,?)",
                    (mision.id, mision.nombre, mision.descripcion, mision.prioridad, mision.estado, json.dumps({"objetivo": objetivo, "zona": zona, "duracion": duracion}))
                )
            except Exception as e:
                self.logger.error(f"Persistencia misión falló: {e}")
            return {"exito": True, "mision_id": mision.id, "mensaje": "Misión creada exitosamente"}
        except Exception as e:
            return {"exito": False, "error": str(e)}
    
    def _comando_listar_misiones(self, parametros):
        estado_str = parametros.get('estado', '')
        prioridad_str = parametros.get('prioridad', '')
        filtros = []
        valores = []
        if estado_str:
            filtros.append("estado = ?")
            valores.append(estado_str)
        if prioridad_str:
            filtros.append("prioridad = ?")
            valores.append(prioridad_str)
        where_clause = f"WHERE {' AND '.join(filtros)}" if filtros else ""
        try:
            filas = self.conexion_bd.ejecutar_query(
                f"SELECT id, nombre, descripcion, prioridad, estado, fecha_creacion, parametros FROM misiones {where_clause}",
                tuple(valores)
            )
            misiones = []
            for row in filas:
                misiones.append({
                    'id': row[0], 'nombre': row[1], 'descripcion': row[2], 'prioridad': row[3], 'estado': row[4],
                    'fecha_creacion': row[5], 'parametros': row[6]
                })
            return {
                "exito": True,
                "misiones": misiones,
                "total": len(misiones)
            }
        except Exception as e:
            estado = None
            if estado_str:
                try:
                    estado = EstadoMision(estado_str)
                except:
                    pass
            misiones = self.gestor_misiones.listar_misiones(estado)
            return {
                "exito": True,
                "misiones": [mis.to_dict() for mis in misiones],
                "total": len(misiones)
            }
    
    def _comando_activar_satelite(self, parametros):
        satelite_id = parametros.get('satelite_id', '')
        
        if not satelite_id:
            return {"exito": False, "error": "ID de satélite requerido"}
        
        satelite = self.gestor_satelites.obtener_satelite(satelite_id)
        if not satelite:
            return {"exito": False, "error": "Satélite no encontrado"}
        
        if satelite.activar():
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE satelites SET estado = ? WHERE id = ?",
                    (satelite.estado, satelite.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia activar satélite falló: {e}")
            return {"exito": True, "mensaje": "Satélite activado exitosamente"}
        else:
            return {"exito": False, "error": "No se pudo activar el satélite"}
    
    def _comando_desactivar_satelite(self, parametros):
        satelite_id = parametros.get('satelite_id', '')
        
        if not satelite_id:
            return {"exito": False, "error": "ID de satélite requerido"}
        
        satelite = self.gestor_satelites.obtener_satelite(satelite_id)
        if not satelite:
            return {"exito": False, "error": "Satélite no encontrado"}
        
        if satelite.desactivar():
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE satelites SET estado = ? WHERE id = ?",
                    (satelite.estado, satelite.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia desactivar satélite falló: {e}")
            return {"exito": True, "mensaje": "Satélite desactivado exitosamente"}
        else:
            return {"exito": False, "error": "No se pudo desactivar el satélite"}
    
    def _comando_asignar_mision(self, parametros):
        satelite_id = parametros.get('satelite_id', '')
        mision_id = parametros.get('mision_id', '')
        
        if not satelite_id or not mision_id:
            return {"exito": False, "error": "ID de satélite y misión requeridos"}
        
        satelite = self.gestor_satelites.obtener_satelite(satelite_id)
        mision = self.gestor_misiones.obtener_mision(mision_id)
        
        if not satelite:
            return {"exito": False, "error": "Satélite no encontrado"}
        if not mision:
            return {"exito": False, "error": "Misión no encontrada"}
        
        if satelite.asignar_mision(mision_id) and mision.asignar_satelite(satelite_id):
            try:
                from json import dumps
                self.conexion_bd.ejecutar_comando(
                    "UPDATE misiones SET satelites_asignados = ? WHERE id = ?",
                    (dumps(mision.satelites_asignados), mision.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia asignar mision falló: {e}")
            return {"exito": True, "mensaje": "Misión asignada exitosamente"}
        else:
            return {"exito": False, "error": "No se pudo asignar la misión"}
    
    def _comando_modificar_mision(self, parametros):
        mision_id = parametros.get('id', '')
        nuevo_estado = parametros.get('estado', '')
        
        if not mision_id or not nuevo_estado:
            return {"exito": False, "error": "ID de misión y nuevo estado requeridos"}
        
        mision = self.gestor_misiones.obtener_mision(mision_id)
        if not mision:
            return {"exito": False, "error": "Misión no encontrada"}
        
        try:
            if nuevo_estado == "pendiente":
                mision.estado = EstadoMision.PENDIENTE
            elif nuevo_estado == "en_curso":
                mision.estado = EstadoMision.EN_CURSO
            elif nuevo_estado == "completada":
                mision.estado = EstadoMision.COMPLETADA
            elif nuevo_estado == "cancelada":
                mision.estado = EstadoMision.CANCELADA
            elif nuevo_estado == "fallida":
                mision.estado = EstadoMision.FALLIDA
            else:
                return {"exito": False, "error": "Estado no válido"}
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE misiones SET estado = ? WHERE id = ?",
                    (mision.estado, mision.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia modificar mision falló: {e}")
            return {"exito": True, "mensaje": f"Estado de misión cambiado a {nuevo_estado}"}
            
        except Exception as e:
            return {"exito": False, "error": f"No se pudo modificar la misión: {str(e)}"}
    
    def _comando_estado_salud(self, parametros):
        satelite_id = parametros.get('satelite_id', '')
        
        if not satelite_id:
            return {"exito": False, "error": "ID de satélite requerido"}
        
        satelite = self.gestor_satelites.obtener_satelite(satelite_id)
        if not satelite:
            return {"exito": False, "error": "Satélite no encontrado"}
        
        return {
            "exito": True,
            "estado_salud": satelite.obtener_estado_salud(),
            "telemetria": satelite.telemetria
        }
    
    def _comando_listar_telemetria(self, parametros):
        satelite_id = parametros.get('satelite_id', '')
        limite = parametros.get('limite', 100)
        filtros = []
        valores = []
        if satelite_id:
            filtros.append("satelite_id = ?")
            valores.append(satelite_id)
        where_clause = f"WHERE {' AND '.join(filtros)}" if filtros else ""
        try:
            filas = self.conexion_bd.ejecutar_query(
                f"SELECT satelite_id, timestamp, tipo_dato, valor, unidad, calidad FROM telemetria {where_clause} ORDER BY timestamp DESC LIMIT ?",
                tuple(valores + [limite])
            )
            registros = []
            for row in filas:
                registros.append({
                    'satelite_id': row[0], 'timestamp': row[1], 'tipo_dato': row[2], 'valor': row[3], 'unidad': row[4], 'calidad': row[5]
                })
            return {"exito": True, "telemetria": registros, "total": len(registros)}
        except Exception as e:
            return {"exito": False, "error": f"No se pudo listar telemetría: {str(e)}"}
    
    def _comando_ayuda(self, parametros):
        return {
            "exito": True,
            "comandos_disponibles": list(self.comandos.keys()),
            "descripcion": "Servidor de satélites. Comandos: crear/listar satélites, sensores, misiones; activar/desactivar; telemetría."
        }
    
    def _comando_iniciar_mision(self, parametros):
        """Inicia una misión pendiente"""
        mision_id = parametros.get('mision_id', '')
        
        if not mision_id:
            return {"exito": False, "error": "ID de misión requerido"}
        
        mision = self.gestor_misiones.obtener_mision(mision_id)
        if not mision:
            return {"exito": False, "error": "Misión no encontrada"}
        
        if mision.iniciar():
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE misiones SET estado = ? WHERE id = ?",
                    (mision.estado, mision.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia iniciar misión falló: {e}")
            return {"exito": True, "mensaje": "Misión iniciada exitosamente"}
        else:
            return {"exito": False, "error": "No se pudo iniciar la misión"}
    
    def _comando_completar_mision(self, parametros):
        """Completa una misión en curso"""
        mision_id = parametros.get('mision_id', '')
        
        if not mision_id:
            return {"exito": False, "error": "ID de misión requerido"}
        
        mision = self.gestor_misiones.obtener_mision(mision_id)
        if not mision:
            return {"exito": False, "error": "Misión no encontrada"}
        
        if mision.completar():
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE misiones SET estado = ? WHERE id = ?",
                    (mision.estado, mision.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia completar misión falló: {e}")
            return {"exito": True, "mensaje": "Misión completada exitosamente"}
        else:
            return {"exito": False, "error": "No se pudo completar la misión"}
    
    def _comando_cancelar_mision(self, parametros):
        """Cancela una misión pendiente"""
        mision_id = parametros.get('mision_id', '')
        motivo = parametros.get('motivo', 'Sin motivo especificado')
        
        if not mision_id:
            return {"exito": False, "error": "ID de misión requerido"}
        
        mision = self.gestor_misiones.obtener_mision(mision_id)
        if not mision:
            return {"exito": False, "error": "Misión no encontrada"}
        
        if mision.cancelar(motivo):
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE misiones SET estado = ? WHERE id = ?",
                    (mision.estado, mision.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia cancelar misión falló: {e}")
            return {"exito": True, "mensaje": "Misión cancelada exitosamente"}
        else:
            return {"exito": False, "error": "No se pudo cancelar la misión"}
    
    def _comando_marcar_mision_fallida(self, parametros):
        """Marca una misión como fallida"""
        mision_id = parametros.get('mision_id', '')
        motivo = parametros.get('motivo', 'Sin motivo especificado')
        
        if not mision_id:
            return {"exito": False, "error": "ID de misión requerido"}
        
        mision = self.gestor_misiones.obtener_mision(mision_id)
        if not mision:
            return {"exito": False, "error": "Misión no encontrada"}
        
        if mision.marcar_fallida(motivo):
            try:
                self.conexion_bd.ejecutar_comando(
                    "UPDATE misiones SET estado = ? WHERE id = ?",
                    (mision.estado, mision.id)
                )
            except Exception as e:
                self.logger.error(f"Persistencia marcar misión fallida falló: {e}")
            return {"exito": True, "mensaje": "Misión marcada como fallida"}
        else:
            return {"exito": False, "error": "No se pudo marcar la misión como fallida"}
    
    def detener(self):
        self.logger.info("Deteniendo servidor...")
        self.ejecutando = False
        
        for cliente in self.clientes_conectados:
            try:
                cliente.close()
            except:
                pass
        
        self.conexion_red.cerrar_servidor()
        self.logger.info("Servidor detenido")


if __name__ == "__main__":
    servidor = ServidorApp()
    
    try:
        if servidor.iniciar():
            print("Servidor iniciado. Presiona Ctrl+C para detener.")
            
            while True:
                time.sleep(1)
                
    except KeyboardInterrupt:
        print("\nDeteniendo servidor...")
        servidor.detener()
        print("Servidor detenido.")
