"""Licenciamento local demonstrativo; não substitui um serviço comercial seguro."""
from pathlib import Path
import json, hashlib, hmac
from core.paths import user_data_dir

LICENSE_FILE = user_data_dir() / "license.json"
# Chave pública de demonstração apenas. Não utilizar como segredo comercial.
DEMO_SECRET=b"MSM-DEMO-ONLY-CHANGE-BEFORE-COMMERCIAL-RELEASE"

def make_demo_key(customer,edition="PRO"):
    payload=f"{customer}|{edition}"
    sig=hmac.new(DEMO_SECRET,payload.encode(),hashlib.sha256).hexdigest()[:20].upper()
    return f"MSM-{edition}-{sig}",payload

def activate(key,customer,edition="PRO"):
    expected,_=make_demo_key(customer,edition)
    if not hmac.compare_digest(key.strip().upper(),expected):
        return False,"Chave inválida para esta demonstração."
    LICENSE_FILE.parent.mkdir(parents=True,exist_ok=True)
    LICENSE_FILE.write_text(json.dumps({"customer":customer,"edition":edition,"key":key,"status":"DEMO-ACTIVE"},indent=2),encoding="utf-8")
    return True,"Licença demonstrativa activada."

def status():
    if not LICENSE_FILE.exists(): return "Não activada — modo avaliação"
    try:
        d=json.loads(LICENSE_FILE.read_text(encoding="utf-8"))
        return f'{d.get("edition","")} • {d.get("status","")}: {d.get("customer","")}'
    except Exception: return "Ficheiro de licença inválido"
