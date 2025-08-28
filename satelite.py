
import uuid, random
from datetime import datetime

class EstadoSatelite:
    LANZANDO = "lanzando"
    EN_ORBITA = "en_orbita"
    OPERATIVO = "operativo"
    MANTENIMIENTO = "mantenimiento"
    FUERA_DE_SERVICIO = "fuera_de_servicio"

class TipoSatelite:
    COMUNICACIONES = "comunicaciones"
    OBSERVACION = "observacion"
    NAVEGACION = "navegacion"
    CIENTIFICO = "cientifico"
    MILITAR = "militar"

class Satelite:
    
    def __init__(self, nombre, tipo, orbita_altura=400.0):
        self.id = str(uuid.uuid4())
        self.nombre = nombre
        self.tipo = tipo
        self.estado = EstadoSatelite.LANZANDO
        self.orbita_altura = orbita_altura
        self.fecha_lanzamiento = None
        self.bateria_nivel = 100.0
        self.combustible_nivel = 100.0
        self.temperatura = 20.0
        self.sensores = []
        self.misiones_activas = []
        self.telemetria = {}
    
    def devolver_json(self, accion):
        return {
            "accion": accion,
            "nombre": self.nombre,
            "tipo": self.tipo,
            "orbita_altura": self.orbita_altura,
            "estado": self.estado
        }
    
    def lanzar(self):
        if self.estado != EstadoSatelite.LANZANDO:
            return False
        
        self.estado = EstadoSatelite.EN_ORBITA
        self.fecha_lanzamiento = datetime.now()
        return True
    
    def activar(self):
        if self.estado not in [EstadoSatelite.EN_ORBITA, EstadoSatelite.MANTENIMIENTO]:
            return False
        
        self.estado = EstadoSatelite.OPERATIVO
        return True
    
    def desactivar(self):
        if self.estado != EstadoSatelite.OPERATIVO:
            return False
        
        self.estado = EstadoSatelite.EN_ORBITA
        return True
    
    def entrar_mantenimiento(self):
        if self.estado != EstadoSatelite.OPERATIVO:
            return False
        
        self.estado = EstadoSatelite.MANTENIMIENTO
        return True
    
    def agregar_sensor(self, sensor):
        self.sensores.append(sensor)
    
    def asignar_mision(self, mision_id):
        if mision_id not in self.misiones_activas:
            self.misiones_activas.append(mision_id)
            return True
        return False
    
    def desasignar_mision(self, mision_id):
        if mision_id in self.misiones_activas:
            self.misiones_activas.remove(mision_id)
            return True
        return False
    
    def simular_operacion(self, tiempo_horas):
        if self.estado != EstadoSatelite.OPERATIVO:
            print(f"Satélite no está operativo para simular operación")
            return
        
        consumo_bateria = tiempo_horas * 0.1
        consumo_combustible = tiempo_horas * 0.05
        
        self.bateria_nivel = max(0, self.bateria_nivel - consumo_bateria)
        self.combustible_nivel = max(0, self.combustible_nivel - consumo_combustible)
        
        self.temperatura = 20.0 + random.uniform(-5, 5)
        
        self.telemetria = {
            'bateria': self.bateria_nivel,
            'combustible': self.combustible_nivel,
            'temperatura': self.temperatura,
            'timestamp': datetime.now().isoformat()
        }
    
    def obtener_estado_salud(self):
        return {
            'bateria': self.bateria_nivel,
            'combustible': self.combustible_nivel,
            'temperatura': self.temperatura,
            'estado': self.estado,
            'sensores_activos': len(self.sensores),
            'misiones_activas': len(self.misiones_activas)
        }
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'tipo': self.tipo,
            'estado': self.estado,
            'orbita_altura': self.orbita_altura,
            'fecha_lanzamiento': self.fecha_lanzamiento.isoformat() if self.fecha_lanzamiento else None,
            'bateria_nivel': self.bateria_nivel,
            'combustible_nivel': self.combustible_nivel,
            'temperatura': self.temperatura,
            'sensores': len(self.sensores),
            'misiones_activas': self.misiones_activas
        }
    
    def __str__(self):
        return f"Satélite: {self.nombre} - Tipo: {self.tipo} - Estado: {self.estado}"


class GestorSatelites:
    
    def __init__(self):
        self.satelites = {}
    
    def crear_satelite(self, nombre, tipo, orbita_altura=400.0):
        satelite = Satelite(nombre, tipo, orbita_altura)
        self.satelites[satelite.id] = satelite
        print(f"Satélite '{nombre}' creado con ID: {satelite.id}")
        return satelite
    
    def obtener_satelite(self, satelite_id):
        return self.satelites.get(satelite_id)
    
    def listar_satelites(self, estado=None):
        if estado:
            return [sat for sat in self.satelites.values() if sat.estado == estado]
        return list(self.satelites.values())
    
    def satelites_por_tipo(self, tipo):
        return [sat for sat in self.satelites.values() if sat.tipo == tipo]
    
    def eliminar_satelite(self, satelite_id):
        if satelite_id in self.satelites:
            del self.satelites[satelite_id]
            print(f"Satélite {satelite_id} eliminado")
            return True
        return False


if __name__ == "__main__":
    gestor = GestorSatelites()
    
    sat1 = gestor.crear_satelite("GPS-001", TipoSatelite.NAVEGACION, 20200.0)
    sat2 = gestor.crear_satelite("OBS-001", TipoSatelite.OBSERVACION, 700.0)
    
    sat1.lanzar()
    sat1.activar()
    
    sat1.simular_operacion(2.0)
    
    print(f"Estado de salud: {sat1.obtener_estado_salud()}")
    
    print("\nSatélites operativos:")
    for sat in gestor.listar_satelites(EstadoSatelite.OPERATIVO):
        print(f"- {sat.nombre}: {sat.estado}")
