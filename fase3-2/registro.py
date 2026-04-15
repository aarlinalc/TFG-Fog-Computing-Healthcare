from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import jwt
import datetime
from neo4j import GraphDatabase
import os

app = FastAPI()

# Credenciales de tu Neo4j interno en Kubernetes
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://neo4j-service:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "passwordTFG123")

# Clave secreta para firmar los JWT (¡Esta misma clave debe estar en el servicio Auth!)
SECRET_KEY = os.getenv("JWT_SECRET", "super_secreto_tfg_2024")

# Conexión a la base de datos
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

class SolicitudRegistro(BaseModel):
    sensor_id: str
    paciente_id: str

@app.post("/registrar")
def registrar_dispositivo(datos: SolicitudRegistro):
    print(f"--> [REGISTRO] Petición de alta para sensor: {datos.sensor_id}")
    
    # --- NUEVO: Generación de JWT (JSON Web Token) ---
    payload = {
        "sensor_id": datos.sensor_id,
        "paciente_id": datos.paciente_id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=365) # Caduca en 1 año
    }
    
    # Firmamos el token matemáticamente
    nuevo_token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    # ------------------------------------------------
    
    # Consulta Cypher para guardar el sensor y su token en Neo4j
    # (Aunque Auth validará la firma matemática, guardarlo nos sirve de registro/auditoría)
    query = """
    MERGE (d:DispositivoRegistrado {sensor_id: $sensor_id})
    SET d.paciente_id = $paciente_id, d.token = $token
    RETURN d.token AS token
    """
    
    try:
        with driver.session() as session:
            result = session.run(query, sensor_id=datos.sensor_id, paciente_id=datos.paciente_id, token=nuevo_token)
            record = result.single()
            if record:
                return {
                    "mensaje": "Dispositivo registrado correctamente con JWT",
                    "sensor_id": datos.sensor_id,
                    "token_asignado": record["token"] # Esto ahora devolverá un string largo (el JWT)
                }
            else:
                raise HTTPException(status_code=500, detail="No se pudo guardar en la base de datos")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")