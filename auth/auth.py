from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import jwt
import os

app = FastAPI()

# ¡IMPORTANTE! Debe ser exactamente la misma clave que pusimos en registro.py
SECRET_KEY = os.getenv("JWT_SECRET", "super_secreto_tfg_2026")

class SolicitudToken(BaseModel):
    token: str

@app.post("/verificar")
def verificar_token(req: SolicitudToken):
    print(f"--> [AUTH] Verificando token JWT...")
    
    try:
        # Magia del JWT: desciframos y verificamos la firma sin tocar la base de datos
        payload = jwt.decode(req.token, SECRET_KEY, algorithms=["HS256"])
        
        print(f"--> [AUTH] Token válido para el sensor: {payload.get('sensor_id')}")
        
        # Si la firma es válida y no ha caducado, damos luz verde
        return {"permitido": True, "sensor_id": payload.get("sensor_id")}
        
    except jwt.ExpiredSignatureError:
        print("--> [AUTH] Error: El token ha caducado.")
        return {"permitido": False, "motivo": "Token caducado"}
        
    except jwt.InvalidTokenError:
        print("--> [AUTH] Error: Firma de token inválida o token corrupto.")
        return {"permitido": False, "motivo": "Token inválido"}
        
    except Exception as e:
        print(f"--> [AUTH] Error inesperado: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")