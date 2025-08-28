#!/usr/bin/env python3

import uuid, random
from datetime import datetime

class TipoSensor:
    CAMARA_VISIBLE = "camara_visible"
    CAMARA_INFRARROJA = "camara_infrarroja"
    RADAR = "radar"
    GPS = "gps"
    ESPECTROMETRO = "espectrometro"
    MAGNETOMETRO = "magnetometro"
    TERMOMETRO = "termometro"

class EstadoSensor:
    ACTIVO = "activo"
    INACTIVO = "inactivo"
    CALIBRANDO = "calibrando"
    ERROR = "error"
    MANTENIMIENTO = "mantenimiento"

class ModoOperacion:
    CONTINUO = "continuo"
    ON_DEMAND = "on_demand"
    PROGRAMADO = "programado"

class Sensor:
    
    def __init__(self, nombre, tipo, precision=0.95):
        self.id = str(uuid.uuid4())
        self.nombre = nombre
        self.tipo = tipo
        self.precision = precision
        self.estado = EstadoSensor.INACTIVO
        self.modo_operacion = ModoOperacion.ON_DEMAND
        self.fecha_ultima_calibracion = None
        self.temperatura_operacion = 20.0
        self.datos_capturados = []
        self.metricas = {}
    
    def devolver_json(self, accion):
        return {
            "accion": accion,
            "nombre": self.nombre,
            "tipo": self.tipo,
            "precision": self.precision,
            "estado": self.estado,
            "modo_operacion": self.modo_operacion
        }
    
    def activar(self):
        if self.estado == EstadoSensor.INACTIVO:
            self.estado = EstadoSensor.ACTIVO
            return True
        return False
    
    def desactivar(self):
        if self.estado == EstadoSensor.ACTIVO:
            self.estado = EstadoSensor.INACTIVO
            return True
        return False
    
    def calibrar(self):
        if self.estado != EstadoSensor.ACTIVO:
            return False
        
        self.estado = EstadoSensor.CALIBRANDO
        
        self.fecha_ultima_calibracion = datetime.now()
        self.estado = EstadoSensor.ACTIVO
        return True
    
    def capturar_datos(self, parametros=None):
        if self.estado != EstadoSensor.ACTIVO:
            return {"error": f"Sensor no está activo (estado: {self.estado})"}
        
        if not parametros:
            parametros = {}
        
        datos = self._simular_captura(parametros)
        
        datos['timestamp'] = datetime.now().isoformat()
        datos['sensor_id'] = self.id
        datos['precision'] = self.precision
        datos['estado'] = self.estado
        
        self.datos_capturados.append(datos)
        self._actualizar_metricas(datos)
        
        return datos
    
    def _simular_captura(self, parametros):
        datos = {}
        
        if self.tipo == TipoSensor.CAMARA_VISIBLE:
            datos = {
                'tipo': 'imagen_visible',
                'resolucion': f"{random.randint(1000, 4000)}x{random.randint(1000, 4000)}",
                'formato': 'RGB',
                'luminosidad': random.uniform(0.1, 1.0),
                'contraste': random.uniform(0.5, 1.5)
            }
        
        elif self.tipo == TipoSensor.RADAR:
            datos = {
                'tipo': 'datos_radar',
                'frecuencia': random.uniform(1, 40),
                'potencia_transmision': random.uniform(100, 1000),
                'rango_maximo': random.uniform(100, 1000)
            }
        
        elif self.tipo == TipoSensor.GPS:
            datos = {
                'tipo': 'posicion_gps',
                'latitud': random.uniform(-90, 90),
                'longitud': random.uniform(-180, 180),
                'altitud': random.uniform(0, 1000)
            }
        
        else:
            datos = {
                'tipo': 'datos_genericos',
                'valor': random.uniform(0, 100),
                'unidad': 'unidades'
            }
        
        datos.update(parametros)
        return datos
    
    def _actualizar_metricas(self, datos):
        if 'metricas_basicas' not in self.metricas:
            self.metricas['metricas_basicas'] = {
                'total_capturas': 0,
                'ultima_captura': None
            }
        
        self.metricas['metricas_basicas']['total_capturas'] += 1
        self.metricas['metricas_basicas']['ultima_captura'] = datetime.now().isoformat()
        
        if self.tipo == TipoSensor.CAMARA_VISIBLE or self.tipo == TipoSensor.CAMARA_INFRARROJA:
            if 'metricas_camara' not in self.metricas:
                self.metricas['metricas_camara'] = {
                    'imagenes_capturadas': 0
                }
            
            self.metricas['metricas_camara']['imagenes_capturadas'] += 1
    
    def obtener_estado_salud(self):
        return {
            'estado': self.estado,
            'precision': self.precision,
            'temperatura': self.temperatura_operacion,
            'total_capturas': len(self.datos_capturados),
            'ultima_calibracion': self.fecha_ultima_calibracion.isoformat() if self.fecha_ultima_calibracion else None
        }
    
    def obtener_metricas(self):
        return self.metricas
    
    def limpiar_datos_antiguos(self, dias):
        datos_originales = len(self.datos_capturados)
        
        fecha_limite = datetime.now().timestamp() - (dias * 24 * 3600)
        
        self.datos_capturados = [
            datos for datos in self.datos_capturados
            if 'timestamp' in datos and datetime.fromisoformat(datos['timestamp']).timestamp() > fecha_limite
        ]
        
        _ = datos_originales - len(self.datos_capturados)
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'tipo': self.tipo,
            'estado': self.estado,
            'precision': self.precision,
            'modo_operacion': self.modo_operacion,
            'ultima_calibracion': self.fecha_ultima_calibracion.isoformat() if self.fecha_ultima_calibracion else None,
            'temperatura_operacion': self.temperatura_operacion,
            'total_datos': len(self.datos_capturados),
            'metricas': self.metricas
        }
    
    def __str__(self):
        return f"Sensor: {self.nombre} - Tipo: {self.tipo} - Estado: {self.estado}"


class GestorSensores:
    
    def __init__(self):
        self.sensores = {}
    
    def crear_sensor(self, nombre, tipo, precision=0.95):
        sensor = Sensor(nombre, tipo, precision)
        self.sensores[sensor.id] = sensor
        print(f"Sensor '{nombre}' creado con ID: {sensor.id}")
        return sensor
    
    def obtener_sensor(self, sensor_id):
        return self.sensores.get(sensor_id)
    
    def listar_sensores(self, estado=None):
        if estado:
            return [sen for sen in self.sensores.values() if sen.estado == estado]
        return list(self.sensores.values())
    
    def sensores_por_tipo(self, tipo):
        return [sen for sen in self.sensores.values() if sen.tipo == tipo]
    
    def activar_todos_sensores(self):
        for sensor in self.sensores.values():
            if sensor.estado == EstadoSensor.INACTIVO:
                sensor.activar()
    
    def desactivar_todos_sensores(self):
        for sensor in self.sensores.values():
            if sensor.estado == EstadoSensor.ACTIVO:
                sensor.desactivar()
    
    def eliminar_sensor(self, sensor_id):
        if sensor_id in self.sensores:
            del self.sensores[sensor_id]
            print(f"Sensor {sensor_id} eliminado")
            return True
        return False


if __name__ == "__main__":
    gestor = GestorSensores()
    
    camara = gestor.crear_sensor("Cámara Principal", TipoSensor.CAMARA_VISIBLE, 0.98)
    radar = gestor.crear_sensor("Radar de Navegación", TipoSensor.RADAR, 0.95)
    gps = gestor.crear_sensor("GPS Interno", TipoSensor.GPS, 0.99)
    
    camara.activar()
    radar.activar()
    gps.activar()
    
    datos_camara = camara.capturar_datos()
    datos_radar = radar.capturar_datos()
    datos_gps = gps.capturar_datos()
    
    print(f"Datos cámara: {datos_camara}")
    print(f"Datos radar: {datos_radar}")
    print(f"Datos GPS: {datos_gps}")
    
    print(f"\nEstado de salud cámara: {camara.obtener_estado_salud()}")
    
    print("\nSensores activos:")
    for sensor in gestor.listar_sensores(EstadoSensor.ACTIVO):
        print(f"- {sensor.nombre}: {sensor.estado}")
