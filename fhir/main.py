from fastapi import FastAPI, Body
from datetime import datetime
import pytz

app = FastAPI()

@app.post("/convertir")
def convertir_a_fhir(data: dict = Body(...)):
    sensor_id = data.get("sensor_id", "Desconocido")
    temp = data.get("temperatura", 0.0)
    
    # Generamos el timestamp actual en formato ISO 8601 (Requisito de FHIR)
    fecha_hora = datetime.now(pytz.utc).isoformat()

    # Estructura oficial de un recurso 'Observation' de HL7 FHIR
    recurso_fhir = {
        "resourceType": "Observation",
        "status": "final",
        "category": [
            {
                "coding": [
                    {"system": "http://terminology.hl7.org/CodeSystem/observation-category", "code": "vital-signs", "display": "Vital Signs"}
                ]
            }
        ],
        "code": {
            "coding": [
                {"system": "http://loinc.org", "code": "8310-5", "display": "Body temperature"}
            ]
        },
        "subject": {"reference": f"Patient/{sensor_id}"},
        "effectiveDateTime": fecha_hora,
        "valueQuantity": {
            "value": temp,
            "unit": "C",
            "system": "http://unitsofmeasure.org",
            "code": "Cel"
        }
    }
    
    print(f"🏥 [FHIR CLOUD] Recurso Observation generado para {sensor_id}: {temp}ºC", flush=True)
    return {"status": "ok", "fhir_resource": recurso_fhir}