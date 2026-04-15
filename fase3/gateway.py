from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os

app = FastAPI()

# URLs internas de los microservicios
TRADUCTOR_URL = os.getenv("TRADUCTOR_URL", "http://api-service:8000/datos")
AUTH_URL = os.getenv("AUTH_URL", "http://auth-service:8082/verificar")

# Ahora el sensor DEBE enviar su token junto con los datos
class SensorData(BaseModel):
    sensor_id: str
    temperatura: float
    token: str

@app.post("/ingesta")
def recibir_datos_sensor(data: SensorData):
    print(f"--> [GATEWAY] Petición recibida de: {data.sensor_id}. Verificando seguridad...")
    
    # ---------------------------------------------------------
    # 1. FASE DE SEGURIDAD (Preguntar al Guardia)
    # ---------------------------------------------------------
    try:
        respuesta_auth = requests.post(AUTH_URL, json={"token": data.token}, timeout=5)
        # Si el microservicio Auth falla, lanzamos error
        respuesta_auth.raise_for_status()
        resultado_auth = respuesta_auth.json()
        
        # Si el token no existe en la BD (CORREGIDO EL 'not')
        if not resultado_auth.get("permitido"):
            raise HTTPException(status_code=401, detail="ACCESO DENEGADO: Token invalido o inexistente")
            
        # Extra de seguridad: Comprobar que el token pertenece a ese sensor concreto y no a otro
        if resultado_auth.get("sensor_id") != data.sensor_id:
            raise HTTPException(status_code=403, detail="ACCESO DENEGADO: El token no pertenece a este sensor")
            
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Fallo interno de seguridad: {str(e)}")

    # ---------------------------------------------------------
    # 2. FASE DE ENRUTAMIENTO (Luz verde, enviar al Traductor)
    # ---------------------------------------------------------
    try:
        # Preparamos los datos limpios (sin el token) para el Traductor
        datos_limpios = {"sensor_id": data.sensor_id, "temperatura": data.temperatura}
        
        respuesta_trad = requests.post(TRADUCTOR_URL, json=datos_limpios, timeout=5)
        respuesta_trad.raise_for_status()
        
        return {
            "mensaje": "Acceso autorizado. Dato guardado con exito.",
            "detalles": respuesta_trad.json()
        }
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Fallo de comunicacion con Traductor: {str(e)}")