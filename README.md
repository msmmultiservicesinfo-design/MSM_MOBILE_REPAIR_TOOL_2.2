# MSM Central Server 2.1
API FastAPI para autenticação de técnicos, licenciamento e auditoria.

## Arranque de desenvolvimento
1. Copie `.env.example` para `.env` e configure todos os segredos.
2. `pip install -r requirements.txt`
3. No PowerShell: `Get-Content .env | ForEach-Object { if ($_ -match '^(.*?)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1],$matches[2]) } }`
4. `python bootstrap_admin.py`
5. `uvicorn app:app --host 127.0.0.1 --port 8000`

Em produção, use PostgreSQL, HTTPS atrás de reverse proxy, firewall, backups externos, monitorização, rotação de segredos e política de retenção. Não exponha directamente o servidor de desenvolvimento à Internet. A chave de licença é devolvida uma única vez; a base guarda apenas SHA-256 da chave.
