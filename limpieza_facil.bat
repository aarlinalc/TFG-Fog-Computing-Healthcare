@echo off
echo ===================================================
echo   APAGANDO Y LIMPIANDO EL NODO FOG
echo ===================================================

call kubectl delete deployment --all
call kubectl delete service --all

echo.
echo ¡Limpieza completada! El clúster está vacio.
pause