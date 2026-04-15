from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from neo4j import GraphDatabase
import os

app = FastAPI()

# Conexión a Neo4j interno
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://neo4j-service:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "passwordTFG123")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

class SolicitudToken(BaseModel):
    token: str

@app.post("/verificar")
def verificar_token(req: SolicitudToken):
    print(f"--> [AUTH] Verificando token: {req.token[:8]}...")
    
    # Buscamos en la base de datos si existe un dispositivo con ese token
    query = "MATCH (d:DispositivoRegistrado {token: $token}) RETURN d.sensor_id AS sensor_id"
    
    try:
        with driver.session() as session:
            result = session.run(query, token=req.token)
            record = result.single()
            
            # Si encontramos el token, damos luz verde
            if record:
                return {"permitido": True, "sensor_id": record["sensor_id"]}
            # Si no existe, denegamos el acceso
            else:
                return {"permitido": False}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en base de datos: {str(e)}")