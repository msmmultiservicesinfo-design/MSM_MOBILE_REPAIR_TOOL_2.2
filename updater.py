"""Verificador de actualizações via manifesto HTTPS; não instala executáveis sem validação."""
import json, urllib.request
def check_manifest(url,timeout=12):
    if not url.lower().startswith("https://"):
        raise ValueError("O endereço do manifesto deve usar HTTPS.")
    req=urllib.request.Request(url,headers={"User-Agent":"MSM-Mobile-Repair-Tool/2.0"})
    with urllib.request.urlopen(req,timeout=timeout) as r:
        if r.status!=200: raise RuntimeError(f"Servidor respondeu {r.status}")
        data=json.loads(r.read().decode("utf-8"))
    required=("version","download_url","sha256")
    if any(not data.get(k) for k in required): raise ValueError("Manifesto incompleto.")
    if not data["download_url"].startswith("https://"): raise ValueError("Download deve usar HTTPS.")
    return data
