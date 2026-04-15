from fastapi import FastAPI
from pydantic import BaseModel
from neo4j import GraphDatabase
import os
import socket

app = FastAPI()

# K8s permite usar el nombre del 'Service' como si fuera una IP.
# ¡Fíjate que usamos 'neo4j-service', que es el nombre que le dimos en la Línea 1!
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://neo4j-service:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASS = os.getenv("NEO4J_PASS", "passwordTFG123")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASS))

# Definimos cómo será el JSON que vamos a recibir
class SensorData(BaseModel):
    sensor_id: str
    temperatura: float

@app.post("/datos")
def recibir_datos(data: SensorData):
    hostname = socket.gethostname() # Nombre del Pod (Ej: api-deployment-xxxxx)
    
    # Transformamos el JSON a Cypher
    query = "CREATE (s:MedicionFog {sensor: $sensor_id, temp: $temp, procesado_por: $pod}) RETURN s"
    
    # Enviamos a Neo4j
    with driver.session() as session:
        session.run(query, sensor_id=data.sensor_id, temp=data.temperatura, pod=hostname)
    
    print(f"Petición de {data.sensor_id} procesada por la réplica: {hostname}")
    return {"mensaje": "Dato guardado en Neo4j", "procesado_por": hostname}
    