import uuid
from datetime import datetime

class EstadoMision:
    PENDIENTE = "pendiente"
    EN_CURSO = "en_curso"
    COMPLETADA = "completada"
    CANCELADA = "cancelada"
    FALLIDA = "fallida"

class PrioridadMision:
    BAJA = "baja"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"

class Mision:
    
    def __init__(self, nombre, satelite="", objetivo="", zona="", duracion=0, estado=EstadoMision.PENDIENTE, prioridad=PrioridadMision.MEDIA):
        self.id = str(uuid.uuid4())
        self.nombre = nombre
        self.satelite = satelite
        self.objetivo = objetivo
        self.zona = zona
        self.duracion = duracion
        self.descripcion = f"Objetivo: {objetivo}, Zona: {zona}, Duración: {duracion}h"
        self.prioridad = prioridad
        self.estado = estado
        self.fecha_creacion = datetime.now()
        self.fecha_inicio = None
        self.fecha_fin = None
        self.satelites_asignados = []
        self.sensores_requeridos = []
        self.parametros = {}
        self.resultados = {}
        self.errores = []
    
    def devolver_json(self, accion):
        return {
            "accion": accion,
            "nombre": self.nombre,
            "satelite": self.satelite,
            "objetivo": self.objetivo,
            "zona": self.zona,
            "duracion": self.duracion,
            "estado": self.estado,
            "descripcion": self.descripcion
        }
    
    def iniciar(self):
        if self.estado != EstadoMision.PENDIENTE:
            return False
        
        self.estado = EstadoMision.EN_CURSO
        self.fecha_inicio = datetime.now()
        return True
    
    def completar(self, resultados=None):
        if self.estado != EstadoMision.EN_CURSO:
            return False
        
        self.estado = EstadoMision.COMPLETADA
        self.fecha_fin = datetime.now()
        
        if resultados:
            self.resultados.update(resultados)
        
        return True
    
    def cancelar(self, motivo=""):
        if self.estado in [EstadoMision.COMPLETADA, EstadoMision.FALLIDA]:
            return False
        
        self.estado = EstadoMision.CANCELADA
        self.fecha_fin = datetime.now()
        
        if motivo:
            self.errores.append(f"Cancelada: {motivo}")
        
        return True
    
    def marcar_fallida(self, error):
        if self.estado != EstadoMision.EN_CURSO:
            return False
        
        self.estado = EstadoMision.FALLIDA
        self.fecha_fin = datetime.now()
        self.errores.append(error)
        
        return True
    
    def asignar_satelite(self, satelite_id):
        if satelite_id not in self.satelites_asignados:
            self.satelites_asignados.append(satelite_id)
            return True
        return False
    
    def desasignar_satelite(self, satelite_id):
        if satelite_id in self.satelites_asignados:
            self.satelites_asignados.remove(satelite_id)
            return True
        return False
    
    def agregar_sensor_requerido(self, sensor_id):
        if sensor_id not in self.sensores_requeridos:
            self.sensores_requeridos.append(sensor_id)
            return True
        return False
    
    def establecer_parametro(self, clave, valor):
        self.parametros[clave] = valor
    
    def obtener_parametro(self, clave):
        return self.parametros.get(clave)
    
    def duracion(self):
        if self.fecha_inicio and self.fecha_fin:
            return (self.fecha_fin - self.fecha_inicio).total_seconds() / 3600
        elif self.fecha_inicio:
            return (datetime.now() - self.fecha_inicio).total_seconds() / 3600
        return 0
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'prioridad': self.prioridad,
            'estado': self.estado,
            'fecha_creacion': self.fecha_creacion.isoformat(),
            'fecha_inicio': self.fecha_inicio.isoformat() if self.fecha_inicio else None,
            'fecha_fin': self.fecha_fin.isoformat() if self.fecha_fin else None,
            'satelites_asignados': self.satelites_asignados,
            'sensores_requeridos': self.sensores_requeridos,
            'parametros': self.parametros,
            'resultados': self.resultados,
            'errores': self.errores,
            'duracion_horas': self.duracion()
        }
    
    def __str__(self):
        return f"Misión: {self.nombre} - Estado: {self.estado} - Prioridad: {self.prioridad}"


class GestorMisiones:
    
    def __init__(self):
        self.misiones = {}
    
    def crear_mision(self, nombre, satelite="", objetivo="", zona="", duracion=0, estado=EstadoMision.PENDIENTE, prioridad=PrioridadMision.MEDIA):
        mision = Mision(nombre, satelite, objetivo, zona, duracion, estado, prioridad)
        self.misiones[mision.id] = mision
        print(f"Misión '{nombre}' creada con ID: {mision.id}")
        return mision
    
    def obtener_mision(self, mision_id):
        return self.misiones.get(mision_id)
    
    def listar_misiones(self, estado=None):
        if estado:
            return [mis for mis in self.misiones.values() if mis.estado == estado]
        return list(self.misiones.values())
    
    def misiones_por_prioridad(self, prioridad):
        return [mis for mis in self.misiones.values() if mis.prioridad == prioridad]
    
    def eliminar_mision(self, mision_id):
        if mision_id in self.misiones:
            del self.misiones[mision_id]
            print(f"Misión {mision_id} eliminada")
            return True
        return False


if __name__ == "__main__":
    gestor = GestorMisiones()
    
    mision1 = gestor.crear_mision("Observación Terrestre", "SAT-001", "Monitoreo de cambios climáticos", "Polo Norte", 24, PrioridadMision.ALTA)
    mision2 = gestor.crear_mision("Comunicaciones", "SAT-002", "Servicio de internet satelital", "Global", 48, PrioridadMision.MEDIA)
    
    mision1.iniciar()
    mision1.asignar_satelite("SAT-001")
    mision1.agregar_sensor_requerido("SEN-001")
    
    mision1.completar({"datos_capturados": 1500, "cobertura": "85%"})
    
    print(f"Misión completada: {mision1.to_dict()}")
    
    print("\nMisiones en curso:")
    for mis in gestor.listar_misiones(EstadoMision.EN_CURSO):
        print(f"- {mis.nombre}: {mis.estado}")
    
    print("\nMisiones por prioridad alta:")
    for mis in gestor.misiones_por_prioridad(PrioridadMision.ALTA):
        print(f"- {mis.nombre}: {mis.estado}")
