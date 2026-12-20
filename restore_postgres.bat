@echo off
if "%PG_RESTORE%"=="" set PG_RESTORE=pg_restore
if "%MSM_PG_DSN%"=="" echo Configure MSM_PG_DSN & exit /b 1
if "%~1"=="" echo Uso: restore_postgres.bat ficheiro.dump & exit /b 1
echo ATENCAO: restaurar pode substituir dados existentes.
pause
"%PG_RESTORE%" --clean --if-exists --dbname="%MSM_PG_DSN%" "%~1"
