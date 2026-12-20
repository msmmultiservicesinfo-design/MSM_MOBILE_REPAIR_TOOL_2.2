import os, shutil, datetime
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
url=make_url(os.getenv("MSM_DATABASE_URL","sqlite:///./msm_server.db"))
dest=Path(os.getenv("MSM_BACKUP_DIR","./backups"));dest.mkdir(parents=True,exist_ok=True)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
if url.drivername.startswith("sqlite"):
    src=Path(url.database)
    if not src.exists(): raise SystemExit(f"Base não encontrada: {src}")
    target=dest/f"msm_server_{stamp}.db";shutil.copy2(src,target)
    print(f"Backup criado: {target}")
else:
    raise SystemExit("Para PostgreSQL, configure pg_dump e execute o script ops/backup_postgres.bat")
