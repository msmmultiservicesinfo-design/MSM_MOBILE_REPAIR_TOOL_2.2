@echo off
setlocal
if "%PG_DUMP%"=="" set PG_DUMP=pg_dump
if "%MSM_PG_DSN%"=="" (
 echo Configure MSM_PG_DSN com a ligação PostgreSQL.
 exit /b 1
)
if not exist backups mkdir backups
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set STAMP=%%i
"%PG_DUMP%" "%MSM_PG_DSN%" --format=custom --file="backups\msm_server_%STAMP%.dump"
if errorlevel 1 exit /b 1
echo Backup concluido.
