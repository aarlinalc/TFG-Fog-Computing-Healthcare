import time
import os
import sys
import warnings
import logging
from neo4j import GraphDatabase
import requests

sys.stdout.reconfigure(line_buffering=True)  # ← Fix buffer

warnings.filterwarnings("ignore")
logging.getLogger("neo4j").setLevel(logging.ERROR)

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://neo4j-service:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "passwordTFG123")
FHIR_URL = os.getenv("FHIR_URL", "http://fhir-service:8083/convertir")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def buscar_anomalias():
    query = """
    MATCH (n:MedicionFog)
    WHERE n.temp > 38.0
    AND n.alerta_enviada IS NULL
    RETURN elementId(n) AS id_nodo, n.sensor AS sensor, n.temp AS temp
    """
    # ↑ Ahora solo coge nodos NO procesados previamente

    try:
        with driver.session() as session:
            resultados = session.run(query).data()
            
            if not resultados:
                print("[INFO] Sin anomalias nuevas.")  # ← Confirma que el bucle corre
                return

            for registro in resultados:
                print(f"⚠️ [ALERTA CRITICA] Fiebre detectada: {registro['temp']}C en {registro['sensor']}", flush=True)

                session.run(
                    "MATCH (n) WHERE elementId(n) = $id_nodo SET n.alerta_enviada = true",
                    id_nodo=registro['id_nodo']
                )

                try:
                    requests.post(
                        FHIR_URL,
                        json={
                            "sensor_id": registro['sensor'],
                            "temperatura": registro['temp'],
                            "tipo_alerta": "Fiebre Alta"
                        },
                        timeout=2
                    )
                    print(f"[FHIR] Enviado correctamente para {registro['sensor']}", flush=True)
                except Exception as e:
                    print(f"[FHIR] Error al enviar: {e}", flush=True)

    except Exception as e:
        print(f"[ERROR Neo4j] {e}", flush=True)

print("Iniciando Servicio de Analisis...", flush=True)
print("Vigilando cada 10 segundos...", flush=True)

while True:
    buscar_anomalias()
    time.sleep(10)