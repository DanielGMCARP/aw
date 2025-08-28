CREATE TABLE IF NOT EXISTS satelites (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('comunicaciones', 'observacion', 'navegacion', 'cientifico', 'militar')),
    estado TEXT NOT NULL CHECK (estado IN ('lanzando', 'en_orbita', 'operativo', 'mantenimiento', 'fuera_de_servicio')),
    orbita_altura REAL NOT NULL CHECK (orbita_altura > 0),
    orbita_inclinacion REAL DEFAULT 0.0 CHECK (orbita_inclinacion >= 0 AND orbita_inclinacion <= 180),
    orbita_periodo REAL,
    fecha_lanzamiento TEXT,
    fecha_ultimo_mantenimiento TEXT,
    vida_util_estimada INTEGER DEFAULT 15 CHECK (vida_util_estimada > 0),
    bateria_nivel REAL DEFAULT 100.0 CHECK (bateria_nivel >= 0 AND bateria_nivel <= 100),
    combustible_nivel REAL DEFAULT 100.0 CHECK (combustible_nivel >= 0 AND combustible_nivel <= 100),
    temperatura REAL DEFAULT 20.0,
    fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sensores (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('camara_visible', 'camara_infrarroja', 'camara_multiespectral', 'radar', 'lidar', 'espectrometro', 'magnetometro', 'acelerometro', 'termometro', 'gps')),
    precision REAL DEFAULT 0.95 CHECK (precision >= 0 AND precision <= 1),
    estado TEXT NOT NULL CHECK (estado IN ('activo', 'inactivo', 'calibrando', 'error', 'mantenimiento')),
    modo_operacion TEXT DEFAULT 'on_demand' CHECK (modo_operacion IN ('continuo', 'intermitente', 'on_demand', 'programado')),
    fecha_ultima_calibracion TEXT,
    fecha_ultimo_mantenimiento TEXT,
    temperatura_operacion REAL DEFAULT 20.0,
    consumo_energia REAL DEFAULT 0.0 CHECK (consumo_energia >= 0),
    ancho_banda REAL DEFAULT 0.0 CHECK (ancho_banda >= 0),
    resolucion REAL DEFAULT 0.0 CHECK (resolucion >= 0),
    cobertura REAL DEFAULT 0.0 CHECK (cobertura >= 0 AND cobertura <= 360),
    satelite_id TEXT,
    fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (satelite_id) REFERENCES satelites (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS misiones (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    prioridad TEXT NOT NULL CHECK (prioridad IN ('baja', 'media', 'alta', 'critica')),
    estado TEXT NOT NULL CHECK (estado IN ('pendiente', 'en_curso', 'completada', 'cancelada', 'fallida')),
    fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
    fecha_inicio TEXT,
    fecha_fin TEXT,
    satelites_asignados TEXT,
    sensores_requeridos TEXT, 
    parametros TEXT, 
    resultados TEXT, 
    errores TEXT 
);

CREATE TABLE IF NOT EXISTS telemetria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    satelite_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    tipo_dato TEXT NOT NULL,
    valor TEXT NOT NULL,
    unidad TEXT,
    calidad REAL DEFAULT 1.0 CHECK (calidad >= 0 AND calidad <= 1),
    FOREIGN KEY (satelite_id) REFERENCES satelites (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    tipo TEXT NOT NULL,
    entidad_id TEXT,
    entidad_tipo TEXT,
    descripcion TEXT NOT NULL,
    severidad TEXT DEFAULT 'info' CHECK (severidad IN ('debug', 'info', 'warning', 'error', 'critical')),
    datos_adicionales TEXT 
);

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    rol TEXT DEFAULT 'usuario' CHECK (rol IN ('admin', 'operador', 'usuario', 'viewer')),
    fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
    ultimo_acceso TEXT,
    activo BOOLEAN DEFAULT 1
);

CREATE TABLE IF NOT EXISTS logs_acceso (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER,
    timestamp TEXT NOT NULL,
    accion TEXT NOT NULL,
    ip_origen TEXT,
    user_agent TEXT,
    exito BOOLEAN NOT NULL,
    detalles TEXT,
    FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE SET NULL
);


CREATE INDEX IF NOT EXISTS idx_satelites_estado ON satelites(estado);
CREATE INDEX IF NOT EXISTS idx_satelites_tipo ON satelites(tipo);
CREATE INDEX IF NOT EXISTS idx_satelites_fecha_lanzamiento ON satelites(fecha_lanzamiento);

CREATE INDEX IF NOT EXISTS idx_sensores_estado ON sensores(estado);
CREATE INDEX IF NOT EXISTS idx_sensores_tipo ON sensores(tipo);
CREATE INDEX IF NOT EXISTS idx_sensores_satelite_id ON sensores(satelite_id);

CREATE INDEX IF NOT EXISTS idx_misiones_estado ON misiones(estado);
CREATE INDEX IF NOT EXISTS idx_misiones_prioridad ON misiones(prioridad);
CREATE INDEX IF NOT EXISTS idx_misiones_fecha_creacion ON misiones(fecha_creacion);

CREATE INDEX IF NOT EXISTS idx_telemetria_satelite_id ON telemetria(satelite_id);
CREATE INDEX IF NOT EXISTS idx_telemetria_timestamp ON telemetria(timestamp);
CREATE INDEX IF NOT EXISTS idx_telemetria_tipo_dato ON telemetria(tipo_dato);

CREATE INDEX IF NOT EXISTS idx_eventos_timestamp ON eventos(timestamp);
CREATE INDEX IF NOT EXISTS idx_eventos_tipo ON eventos(tipo);
CREATE INDEX IF NOT EXISTS idx_eventos_severidad ON eventos(severidad);

CREATE INDEX IF NOT EXISTS idx_usuarios_username ON usuarios(username);
CREATE INDEX IF NOT EXISTS idx_usuarios_rol ON usuarios(rol);

CREATE INDEX IF NOT EXISTS idx_logs_usuario_id ON logs_acceso(usuario_id);
CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs_acceso(timestamp);
CREATE INDEX IF NOT EXISTS idx_logs_exito ON logs_acceso(exito);

INSERT OR REPLACE INTO satelites (id, nombre, tipo, estado, orbita_altura, fecha_lanzamiento) VALUES
('SAT-001', 'GPS-001', 'navegacion', 'operativo', 20200.0, '2025-07-15T10:30:00'),
('SAT-002', 'OBS-001', 'observacion', 'operativo', 700.0, '2025-07-20T14:15:00'),
('SAT-003', 'COM-001', 'comunicaciones', 'operativo', 35786.0, '2025-08-01T09:45:00'),
('SAT-004', 'SCI-001', 'cientifico', 'en_orbita', 500.0, '2025-08-10T16:20:00'),
('SAT-005', 'MIL-001', 'militar', 'mantenimiento', 800.0, '2025-08-20T11:00:00');

INSERT OR REPLACE INTO sensores (id, nombre, tipo, precision, estado, satelite_id) VALUES
('SEN-001', 'Cámara Principal', 'camara_visible', 0.98, 'activo', 'SAT-002'),
('SEN-002', 'Radar de Navegación', 'radar', 0.95, 'activo', 'SAT-001'),
('SEN-003', 'GPS Interno', 'gps', 0.99, 'activo', 'SAT-001'),
('SEN-004', 'Cámara Infrarroja', 'camara_infrarroja', 0.96, 'activo', 'SAT-002'),
('SEN-005', 'Espectrómetro', 'espectrometro', 0.94, 'activo', 'SAT-004'),
('SEN-006', 'Magnetómetro', 'magnetometro', 0.97, 'inactivo', 'SAT-004'),
('SEN-007', 'Antena de Comunicación', 'radar', 0.98, 'activo', 'SAT-003'),
('SEN-008', 'Sensor Térmico', 'termometro', 0.95, 'activo', 'SAT-005');

INSERT OR REPLACE INTO misiones (id, nombre, descripcion, prioridad, estado, fecha_inicio) VALUES
('MIS-001', 'Observación Terrestre', 'Monitoreo de cambios climáticos y desastres naturales', 'alta', 'en_curso', '2025-08-01T08:00:00'),
('MIS-002', 'Servicio GPS', 'Provisión de señales de navegación GPS', 'critica', 'en_curso', '2025-08-05T00:00:00'),
('MIS-003', 'Comunicaciones Satelitales', 'Servicio de internet y comunicaciones', 'alta', 'en_curso', '2025-08-10T00:00:00'),
('MIS-004', 'Investigación Científica', 'Estudios atmosféricos y climáticos', 'media', 'pendiente', NULL),
('MIS-005', 'Vigilancia Militar', 'Monitoreo de seguridad nacional', 'critica', 'en_curso', '2025-08-15T00:00:00');

INSERT OR REPLACE INTO telemetria (satelite_id, timestamp, tipo_dato, valor, unidad, calidad) VALUES
('SAT-001', '2025-08-20T10:00:00', 'bateria', '85.5', 'porcentaje', 0.98),
('SAT-001', '2025-08-20T10:00:00', 'combustible', '92.3', 'porcentaje', 0.97),
('SAT-001', '2025-08-20T10:00:00', 'temperatura', '18.5', 'celsius', 0.99),
('SAT-002', '2025-08-20T10:00:00', 'bateria', '78.2', 'porcentaje', 0.96),
('SAT-002', '2025-08-20T10:00:00', 'combustible', '88.7', 'porcentaje', 0.98),
('SAT-002', '2025-08-20T10:00:00', 'temperatura', '22.1', 'celsius', 0.97),
('SAT-003', '2025-08-20T10:00:00', 'bateria', '91.4', 'porcentaje', 0.99),
('SAT-003', '2025-08-20T10:00:00', 'combustible', '95.8', 'porcentaje', 0.98),
('SAT-003', '2025-08-20T10:00:00', 'temperatura', '19.8', 'celsius', 0.99);

INSERT OR REPLACE INTO eventos (timestamp, tipo, entidad_id, entidad_tipo, descripcion, severidad) VALUES
('2025-08-20T09:30:00', 'sistema', NULL, 'sistema', 'Sistema iniciado correctamente', 'info'),
('2025-08-20T10:00:00', 'telemetria', 'SAT-001', 'satelite', 'Lectura de telemetría completada', 'info'),
('2025-08-20T10:15:00', 'mantenimiento', 'SAT-005', 'satelite', 'Satélite puesto en modo mantenimiento', 'warning'),
('2025-08-20T11:00:00', 'error', 'SEN-006', 'sensor', 'Sensor magnetómetro reporta error de calibración', 'error');

INSERT OR REPLACE INTO usuarios (username, email, password_hash, rol) VALUES
('admin', 'admin@satelites.com', 'hash_admin_password', 'admin'),
('operador1', 'operador1@satelites.com', 'hash_operador_password', 'operador'),
('usuario1', 'usuario1@satelites.com', 'hash_usuario_password', 'usuario'),
('viewer1', 'viewer1@satelites.com', 'hash_viewer_password', 'viewer');


CREATE VIEW IF NOT EXISTS vista_estado_satelites AS
SELECT 
    s.id,
    s.nombre,
    s.tipo,
    s.estado,
    s.orbita_altura,
    s.bateria_nivel,
    s.combustible_nivel,
    s.temperatura,
    COUNT(sen.id) as total_sensores,
    COUNT(CASE WHEN sen.estado = 'activo' THEN 1 END) as sensores_activos
FROM satelites s
LEFT JOIN sensores sen ON s.id = sen.satelite_id
GROUP BY s.id;

CREATE VIEW IF NOT EXISTS vista_misiones_activas AS
SELECT 
    m.id,
    m.nombre,
    m.descripcion,
    m.prioridad,
    m.estado,
    m.fecha_inicio,
    COUNT(s.id) as satelites_asignados
FROM misiones m
LEFT JOIN satelites s ON s.id IN (
    SELECT value FROM json_each(m.satelites_asignados)
)
WHERE m.estado IN ('en_curso', 'pendiente')
GROUP BY m.id;

CREATE VIEW IF NOT EXISTS vista_telemetria_reciente AS
SELECT 
    t.satelite_id,
    s.nombre as nombre_satelite,
    t.timestamp,
    t.tipo_dato,
    t.valor,
    t.unidad,
    t.calidad
FROM telemetria t
JOIN satelites s ON t.satelite_id = s.id
WHERE t.timestamp >= datetime('now', '-24 hours')
ORDER BY t.timestamp DESC;


CREATE TRIGGER IF NOT EXISTS trigger_satelites_actualizacion
AFTER UPDATE ON satelites
BEGIN
    UPDATE satelites SET fecha_actualizacion = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER IF NOT EXISTS trigger_satelites_cambio_estado
AFTER UPDATE ON satelites
WHEN OLD.estado != NEW.estado
BEGIN
    INSERT INTO eventos (timestamp, tipo, entidad_id, entidad_tipo, descripcion, severidad)
    VALUES (
        CURRENT_TIMESTAMP,
        'cambio_estado',
        NEW.id,
        'satelite',
        'Cambio de estado de ' || OLD.estado || ' a ' || NEW.estado,
        'info'
    );
END;

CREATE TRIGGER IF NOT EXISTS trigger_sensores_error
AFTER UPDATE ON sensores
WHEN NEW.estado = 'error'
BEGIN
    INSERT INTO eventos (timestamp, tipo, entidad_id, entidad_tipo, descripcion, severidad)
    VALUES (
        CURRENT_TIMESTAMP,
        'error_sensor',
        NEW.id,
        'sensor',
        'Sensor ' || NEW.nombre || ' reporta error',
        'error'
    );
END;

