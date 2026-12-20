import os
from app import SessionLocal, Technician, ph
email=os.getenv("MSM_ADMIN_EMAIL","admin@msm.local").lower()
password=os.getenv("MSM_ADMIN_PASSWORD","")
if len(password)<14: raise SystemExit("Defina MSM_ADMIN_PASSWORD com pelo menos 14 caracteres no .env")
with SessionLocal() as db:
    if db.query(Technician).filter_by(email=email).first():
        print("Administrador já existe.")
    else:
        db.add(Technician(name="MSM Administrator",email=email,password_hash=ph.hash(password),role="admin"))
        db.commit()
        print("Administrador inicial criado. Altere a palavra-passe após o primeiro acesso.")
