# 🏥 TFG: Arquitectura de Microservicios Segura para e-Health en Fog Computing

![Kubernetes](https://img.shields.io/badge/kubernetes-%23326ce5.svg?style=for-the-badge&logo=kubernetes&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![Neo4j](https://img.shields.io/badge/Neo4j-008CC1?style=for-the-badge&logo=neo4j&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

Este repositorio contiene el código fuente, los manifiestos de despliegue y la documentación de validación correspondientes a mi Trabajo de Fin de Grado (TFG). El proyecto propone y valida una **arquitectura de microservicios altamente escalable, segura y orientada a entornos Fog Computing** para la gestión de telemetría médica y sensores IoMT (Internet of Medical Things).



---

## 📖 Resumen Académico y Validación del Sistema

En la etapa final de este proyecto, se ha llevado a cabo una evaluación exhaustiva de la arquitectura desplegada. El objetivo ha sido garantizar que el sistema no solo sea funcional, sino que cumpla con los rigurosos estándares de seguridad, disponibilidad y rendimiento que exige un ecosistema de salud digital.

### 1. Implementación y Blindaje mediante Seguridad Perimetral
Para proteger la integridad y confidencialidad de la telemetría médica, se han desplegado dos componentes críticos encargados de blindar el clúster:
* **API Gateway Seguro (HTTPS/TLS):** Ejerce como única puerta de entrada pública al sistema (Single Point of Entry). Configurado como punto de terminación TLS, garantiza que todo el tráfico proveniente de los sensores viaje cifrado de extremo a extremo, mitigando ataques *Man-in-the-Middle*.
* **Auth Service (Validación JWT):** Trabaja bajo un modelo *Zero Trust*. Utiliza JSON Web Tokens para validar las identidades de cada sensor en microsegundos. Al ser *stateless* (sin estado), aligera la carga computacional y aísla la responsabilidad de la autorización del resto de la lógica de negocio.

### 2. Análisis de Rendimiento y Pruebas de Estrés
La arquitectura fue sometida a pruebas de carga masiva utilizando **Locust** para evaluar la sobrecarga (overhead) introducida por las capas de cifrado.
* **RPS y Latencia:** El sistema demuestra una excelente capacidad de absorción, estabilizando el flujo de peticiones entrantes. Los tiempos de respuesta se mantienen estables y por debajo de los umbrales críticos, siendo óptimos para la emisión de alertas clínicas en tiempo real.
* **Tasa de Errores:** Se observó un 0% de errores de comunicación tras la sincronización del sistema de autenticación.



### 3. Monitorización y Alta Disponibilidad (HA)
Mediante *Metrics Server* (`kubectl top pods`), se analizó la huella de consumo en el clúster, confirmando la viabilidad del despliegue en nodos Fog con recursos limitados (ej. mini-PCs industriales).
Para garantizar la Alta Disponibilidad, el microservicio principal (Traductor) se escaló horizontalmente a **3 réplicas**. El balanceador interno de Kubernetes distribuye la carga equitativamente; si una réplica sufre un pico de CPU, las otras absorben el tráfico sin interrupción del servicio.

### 4. Conclusiones Técnicas
* **Seguridad:** La sinergia entre HTTPS y JWT elimina los vectores de ataque más comunes en redes IoMT.
* **Escalabilidad:** Kubernetes gestiona el ciclo de vida y el escalado de forma altamente eficiente.
* **Viabilidad:** El flujo *End-to-End* (Sensor ➔ Gateway ➔ Auth ➔ Traductor ➔ Base de Datos) funciona de manera impecable y segura.

---

## 🏗️ Estructura del Proyecto

* **API Gateway:** Proxy inverso y cifrado de entrada.
* **Auth Service:** Validación criptográfica de tokens.
* **Registro Service:** Expuesto temporalmente (NodePort) para el alta administrativa.
* **API Traductora:** Núcleo de procesamiento de datos médicos.
* **Análisis y FHIR Services:** Detección de anomalías térmicas y estandarización al formato HL7 FHIR.
* **Base de Datos (Neo4j):** Persistencia en grafo para historiales clínicos y relaciones estructurales.

---

## 🚀 Guía de Despliegue Local

### Requisitos Previos
* [Docker](https://www.docker.com/)
* [Minikube](https://minikube.sigs.k8s.io/docs/start/)
* [kubectl](https://kubernetes.io/docs/tasks/tools/)

### 1. Iniciar el Orquestador
Arranca Minikube y enlaza el entorno de Docker interno:

minikube start
@FOR /f "tokens=*" %i IN ('minikube -p minikube docker-env') DO @%i

Despliegue de la Capa de Datos (Neo4j)
Se aprovisiona el volumen persistente (PVC dinámico) y se levanta el servicio interno de la base de datos:
kubectl apply -f neo4j-persistencia.yaml
kubectl apply -f neo4j.yaml
kubectl expose deployment neo4j-tfg --name=neo4j-service --port=7687 --target-port=7687 --type=ClusterIP

Despliegue de los Microservicios Internos
kubectl apply -f auth.yaml
kubectl apply -f registro.yaml
kubectl apply -f api.yaml
kubectl apply -f analisis.yaml
kubectl apply -f fhir.yaml

espliegue del Perímetro de Seguridad (Gateway)
kubectl apply -f gateway.yaml

🧪 Pruebas de Integración (Flujo Completo)
minikube service registro-service --url

curl -X POST <URL_DEL_PASO_ANTERIOR>/registrar \
-H "Content-Type: application/json" \
-d "{\"sensor_id\": \"Sensor-Prueba\", \"paciente_id\": \"Paciente-01\"}"

Ingesta Segura de Datos (Simulación)
kubectl port-forward deployment/gateway-deployment 8000:8000
curl -k -X POST https://localhost:8000/ingesta \
-H "Content-Type: application/json" \
-d "{\"sensor_id\": \"Sensor-Prueba\", \"temperatura\": 38.5, \"token\": \"<INSERTA_TU_TOKEN_AQUI>\"}"

Verificación en Neo4j
kubectl port-forward deployment/neo4j-tfg 7474:7474 7687:7687
MATCH (n) RETURN n LIMIT 50
