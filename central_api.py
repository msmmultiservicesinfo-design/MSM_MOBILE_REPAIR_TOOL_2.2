"""Cliente HTTP opcional para API central MSM."""
import json, urllib.request, urllib.error
class MSMAPI:
 def __init__(self,base_url,token=None):
  if not base_url.startswith("https://") and "127.0.0.1" not in base_url and "localhost" not in base_url:
   raise ValueError("A API remota deve usar HTTPS.")
  self.base=base_url.rstrip("/");self.token=token
 def request(self,path,payload=None):
  data=None if payload is None else json.dumps(payload).encode()
  headers={"Content-Type":"application/json"}
  if self.token:headers["Authorization"]="Bearer "+self.token
  req=urllib.request.Request(self.base+path,data=data,headers=headers,method="GET" if payload is None else "POST")
  try:
   with urllib.request.urlopen(req,timeout=15) as r:return json.loads(r.read().decode())
  except urllib.error.HTTPError as e:raise RuntimeError(f"API MSM {e.code}: {e.read().decode(errors='replace')}")
 def login(self,email,password):
  result=self.request("/auth/login",{"email":email,"password":password});self.token=result["access_token"];return result
 def activate_license(self,key,fingerprint):
  return self.request("/license/activate",{"license_key":key,"device_fingerprint":fingerprint})
