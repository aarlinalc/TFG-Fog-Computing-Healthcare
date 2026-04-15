@echo off
echo ===================================================
echo   INICIANDO DESPLIEGUE DEL NODO FOG (TFG AARON)
echo ===================================================

echo.
echo [1/3] Construyendo imagenes Docker en Minikube...
echo ---------------------------------------------------
cd registro
call minikube image build -t registro-api:latest .
cd ../auth
call minikube image build -t auth-api:latest .
cd ../api
call minikube image build -t api-cypher:latest .
cd ../gateway
call minikube image build -t gateway-api:latest .
cd ../analisis
call minikube image build -t analisis-api:latest .
cd ../tfg-fhir
call minikube image build -t tfg-fhir:latest .
cd ..

echo.
echo [2/3] Aplicando configuraciones de Kubernetes (YAMLs)...
echo ---------------------------------------------------
call kubectl apply -f neo4j/neo4j.yaml
call kubectl apply -f registro/registro.yaml
call kubectl apply -f auth/auth.yaml
call kubectl apply -f api/api.yaml
call kubectl apply -f gateway/gateway.yaml
call kubectl apply -f analisis/analisis.yaml
call kubectl apply -f tfg-fhir/fhir.yaml

echo.
echo [3/3] Activando metricas del nodo Fog...
echo ---------------------------------------------------
call minikube addons enable metrics-server

echo.
echo ===================================================
echo  ¡DESPLIEGUE COMPLETADO! Comprobando estado...
echo ===================================================
call kubectl get pods
