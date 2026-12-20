import os, secrets, hashlib, hmac, shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy import create_engine, String, Integer, DateTime, Boolean, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

SECRET=os.getenv("MSM_SECRET_KEY","")
if len(SECRET)<32:
    raise RuntimeError("Configure MSM_SECRET_KEY com pelo menos 32 caracteres no ambiente.")
DB_URL=os.getenv("MSM_DATABASE_URL","sqlite:///./msm_server.db")
connect_args={"check_same_thread":False} if DB_URL.startswith("sqlite") else {}
engine=create_engine(DB_URL,connect_args=connect_args,pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine,expire_on_commit=False)
ph=PasswordHasher()
app=FastAPI(title="MSM Licensing & Technician API",version="2.2.0")
bearer=HTTPBearer()
class Base(DeclarativeBase): pass
class Technician(Base):
    __tablename__="technicians"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    email:Mapped[str]=mapped_column(String(255),unique=True,index=True)
    name:Mapped[str]=mapped_column(String(160))
    password_hash:Mapped[str]=mapped_column(String(500))
    role:Mapped[str]=mapped_column(String(30),default="technician")
    active:Mapped[bool]=mapped_column(Boolean,default=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class License(Base):
    __tablename__="licenses"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    license_key_hash:Mapped[str]=mapped_column(String(64),unique=True,index=True)
    customer:Mapped[str]=mapped_column(String(200))
    edition:Mapped[str]=mapped_column(String(40),default="PRO")
    device_limit:Mapped[int]=mapped_column(Integer,default=1)
    active:Mapped[bool]=mapped_column(Boolean,default=True)
    expires_at:Mapped[Optional[datetime]]=mapped_column(DateTime,nullable=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Activation(Base):
    __tablename__="activations"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    license_id:Mapped[int]=mapped_column(ForeignKey("licenses.id"))
    device_fingerprint:Mapped[str]=mapped_column(String(128))
    activated_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Audit(Base):
    __tablename__="audit_events"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    actor:Mapped[str]=mapped_column(String(255))
    action:Mapped[str]=mapped_column(String(100))
    detail:Mapped[str]=mapped_column(String(1000),default="")
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))

class BusinessCustomer(Base):
    __tablename__="business_customers"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    company:Mapped[str]=mapped_column(String(200),index=True)
    contact_name:Mapped[str]=mapped_column(String(160),default="")
    email:Mapped[str]=mapped_column(String(255),default="")
    phone:Mapped[str]=mapped_column(String(50),default="")
    country:Mapped[str]=mapped_column(String(100),default="Moçambique")
    active:Mapped[bool]=mapped_column(Boolean,default=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
class Subscription(Base):
    __tablename__="subscriptions"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    customer_id:Mapped[int]=mapped_column(ForeignKey("business_customers.id"))
    plan:Mapped[str]=mapped_column(String(60),default="PRO")
    status:Mapped[str]=mapped_column(String(30),default="active")
    starts_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))
    ends_at:Mapped[Optional[datetime]]=mapped_column(DateTime,nullable=True)
class SoftwareRelease(Base):
    __tablename__="software_releases"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    version:Mapped[str]=mapped_column(String(40),unique=True)
    channel:Mapped[str]=mapped_column(String(30),default="stable")
    download_url:Mapped[str]=mapped_column(String(1000),default="")
    sha256:Mapped[str]=mapped_column(String(64),default="")
    notes:Mapped[str]=mapped_column(String(2000),default="")
    mandatory:Mapped[bool]=mapped_column(Boolean,default=False)
    active:Mapped[bool]=mapped_column(Boolean,default=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=lambda:datetime.now(timezone.utc))

Base.metadata.create_all(engine)
def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()
def token_for(t:Technician):
    now=datetime.now(timezone.utc)
    return jwt.encode({"sub":str(t.id),"email":t.email,"role":t.role,"iat":now,"exp":now+timedelta(minutes=int(os.getenv("MSM_TOKEN_MINUTES","30")))},SECRET,algorithm="HS256")
def current_user(creds:HTTPAuthorizationCredentials=Depends(bearer),db:Session=Depends(get_db)):
    try: payload=jwt.decode(creds.credentials,SECRET,algorithms=["HS256"])
    except jwt.PyJWTError: raise HTTPException(401,"Token inválido ou expirado")
    user=db.get(Technician,int(payload["sub"]))
    if not user or not user.active: raise HTTPException(401,"Conta inactiva")
    return user
def admin(user=Depends(current_user)):
    if user.role!="admin": raise HTTPException(403,"Apenas administradores")
    return user
class LoginIn(BaseModel):
    email:str
    password:str
class TechnicianIn(BaseModel):
    name:str
    email:str
    password:str
    role:str="technician"
class LicenseIn(BaseModel):
    customer:str
    edition:str="PRO"
    device_limit:int=1
    expires_at:Optional[datetime]=None
class ActivateIn(BaseModel):
    license_key:str
    device_fingerprint:str
@app.get("/health")
def health(): return {"status":"ok","service":"MSM API","version":"2.2.0"}
@app.post("/auth/login")
def login(data:LoginIn,db:Session=Depends(get_db)):
    user=db.scalar(select(Technician).where(Technician.email==data.email.lower().strip()))
    if not user or not user.active:
        raise HTTPException(401,"Credenciais inválidas")
    try: ph.verify(user.password_hash,data.password)
    except VerifyMismatchError: raise HTTPException(401,"Credenciais inválidas")
    db.add(Audit(actor=user.email,action="login"));db.commit()
    return {"access_token":token_for(user),"token_type":"bearer","technician":{"id":user.id,"name":user.name,"email":user.email,"role":user.role}}
@app.post("/admin/technicians",dependencies=[Depends(admin)])
def create_technician(data:TechnicianIn,db:Session=Depends(get_db)):
    if data.role not in ("admin","technician"): raise HTTPException(400,"Papel inválido")
    if db.scalar(select(Technician).where(Technician.email==data.email.lower().strip())): raise HTTPException(409,"Email já registado")
    t=Technician(name=data.name,email=data.email.lower().strip(),password_hash=ph.hash(data.password),role=data.role)
    db.add(t);db.commit();db.refresh(t)
    return {"id":t.id,"email":t.email,"role":t.role}
@app.get("/admin/technicians",dependencies=[Depends(admin)])
def list_technicians(db:Session=Depends(get_db)):
    return [{"id":t.id,"name":t.name,"email":t.email,"role":t.role,"active":t.active} for t in db.scalars(select(Technician)).all()]
@app.post("/admin/licenses",dependencies=[Depends(admin)])
def create_license(data:LicenseIn,db:Session=Depends(get_db)):
    if data.device_limit<1 or data.device_limit>1000: raise HTTPException(400,"Limite de dispositivos inválido")
    raw="MSM-"+secrets.token_urlsafe(30)
    digest=hashlib.sha256(raw.encode()).hexdigest()
    lic=License(license_key_hash=digest,customer=data.customer,edition=data.edition,device_limit=data.device_limit,expires_at=data.expires_at)
    db.add(lic);db.commit();db.refresh(lic)
    db.add(Audit(actor="admin",action="license_created",detail=f"id={lic.id};customer={lic.customer}"));db.commit()
    return {"license_key":raw,"license_id":lic.id,"customer":lic.customer,"edition":lic.edition,"warning":"A chave é apresentada apenas nesta resposta. Guarde-a em segurança."}
@app.post("/license/activate")
def activate(data:ActivateIn,db:Session=Depends(get_db)):
    digest=hashlib.sha256(data.license_key.encode()).hexdigest()
    lic=db.scalar(select(License).where(License.license_key_hash==digest))
    if not lic or not lic.active: raise HTTPException(403,"Licença inválida ou desactivada")
    now=datetime.now(timezone.utc)
    if lic.expires_at and lic.expires_at.replace(tzinfo=timezone.utc)<now: raise HTTPException(403,"Licença expirada")
    if len(data.device_fingerprint)<16 or len(data.device_fingerprint)>128: raise HTTPException(400,"Fingerprint inválida")
    existing=db.scalar(select(Activation).where(Activation.license_id==lic.id,Activation.device_fingerprint==data.device_fingerprint))
    if not existing:
        count=len(db.scalars(select(Activation).where(Activation.license_id==lic.id)).all())
        if count>=lic.device_limit: raise HTTPException(403,"Limite de dispositivos atingido")
        db.add(Activation(license_id=lic.id,device_fingerprint=data.device_fingerprint));db.commit()
    return {"valid":True,"customer":lic.customer,"edition":lic.edition,"expires_at":lic.expires_at,"device_limit":lic.device_limit}
@app.get("/me")
def me(user=Depends(current_user)):
    return {"id":user.id,"name":user.name,"email":user.email,"role":user.role}
@app.get("/admin/audit",dependencies=[Depends(admin)])
def audit(db:Session=Depends(get_db)):
    return [{"actor":a.actor,"action":a.action,"detail":a.detail,"created_at":a.created_at} for a in db.scalars(select(Audit).order_by(Audit.id.desc()).limit(500)).all()]


from fastapi.responses import HTMLResponse
from fastapi import Body
from sqlalchemy import func

@app.get("/portal", response_class=HTMLResponse)
def portal_home():
    portal_file=Path(__file__).parent/"portal"/"index.html"
    return HTMLResponse(portal_file.read_text(encoding="utf-8"))

class CustomerIn(BaseModel):
    company:str
    contact_name:str=""
    email:str=""
    phone:str=""
    country:str="Moçambique"
class SubscriptionIn(BaseModel):
    customer_id:int
    plan:str="PRO"
    status:str="active"
    ends_at:Optional[datetime]=None
class ReleaseIn(BaseModel):
    version:str
    channel:str="stable"
    download_url:str=""
    sha256:str=""
    notes:str=""
    mandatory:bool=False

@app.get("/admin/overview",dependencies=[Depends(admin)])
def overview(db:Session=Depends(get_db)):
    return {
      "customers":db.scalar(select(func.count()).select_from(BusinessCustomer)) or 0,
      "technicians":db.scalar(select(func.count()).select_from(Technician)) or 0,
      "licenses":db.scalar(select(func.count()).select_from(License)) or 0,
      "activations":db.scalar(select(func.count()).select_from(Activation)) or 0,
      "subscriptions":db.scalar(select(func.count()).select_from(Subscription)) or 0,
      "releases":db.scalar(select(func.count()).select_from(SoftwareRelease)) or 0
    }
@app.get("/admin/customers",dependencies=[Depends(admin)])
def customers(db:Session=Depends(get_db)):
    return [{"id":x.id,"company":x.company,"contact_name":x.contact_name,"email":x.email,"phone":x.phone,"country":x.country,"active":x.active} for x in db.scalars(select(BusinessCustomer).order_by(BusinessCustomer.id.desc())).all()]
@app.post("/admin/customers",dependencies=[Depends(admin)])
def add_customer(data:CustomerIn,db:Session=Depends(get_db)):
    if not data.company.strip(): raise HTTPException(400,"Nome da empresa obrigatório")
    x=BusinessCustomer(company=data.company.strip(),contact_name=data.contact_name,email=data.email.lower().strip(),phone=data.phone,country=data.country)
    db.add(x);db.commit();db.refresh(x)
    return {"id":x.id,"company":x.company}
@app.patch("/admin/customers/{customer_id}",dependencies=[Depends(admin)])
def customer_status(customer_id:int,active:bool=Body(embed=True),db:Session=Depends(get_db)):
    x=db.get(BusinessCustomer,customer_id)
    if not x: raise HTTPException(404,"Cliente não encontrado")
    x.active=active;db.commit();return {"id":x.id,"active":x.active}
@app.get("/admin/licenses",dependencies=[Depends(admin)])
def licenses(db:Session=Depends(get_db)):
    rows=db.scalars(select(License).order_by(License.id.desc())).all()
    out=[]
    for x in rows:
      out.append({"id":x.id,"customer":x.customer,"edition":x.edition,"device_limit":x.device_limit,"active":x.active,"expires_at":x.expires_at.isoformat() if x.expires_at else None,"activations":db.scalar(select(func.count()).select_from(Activation).where(Activation.license_id==x.id)) or 0})
    return out
@app.patch("/admin/licenses/{license_id}",dependencies=[Depends(admin)])
def license_status(license_id:int,active:bool=Body(embed=True),db:Session=Depends(get_db)):
    x=db.get(License,license_id)
    if not x: raise HTTPException(404,"Licença não encontrada")
    x.active=active;db.commit()
    db.add(Audit(actor="admin",action="license_status",detail=f"id={x.id};active={active}"));db.commit()
    return {"id":x.id,"active":x.active}
@app.get("/admin/devices",dependencies=[Depends(admin)])
def devices(db:Session=Depends(get_db)):
    rows=db.scalars(select(Activation).order_by(Activation.id.desc())).all()
    return [{"id":x.id,"license_id":x.license_id,"customer":(db.get(License,x.license_id).customer if db.get(License,x.license_id) else ""),"fingerprint":x.device_fingerprint,"activated_at":x.activated_at.isoformat()} for x in rows]
@app.get("/admin/subscriptions",dependencies=[Depends(admin)])
def subscriptions(db:Session=Depends(get_db)):
    return [{"id":x.id,"customer_id":x.customer_id,"customer":(db.get(BusinessCustomer,x.customer_id).company if db.get(BusinessCustomer,x.customer_id) else "—"),"plan":x.plan,"status":x.status,"starts_at":x.starts_at.isoformat(),"ends_at":x.ends_at.isoformat() if x.ends_at else None} for x in db.scalars(select(Subscription).order_by(Subscription.id.desc())).all()]
@app.post("/admin/subscriptions",dependencies=[Depends(admin)])
def add_subscription(data:SubscriptionIn,db:Session=Depends(get_db)):
    if not db.get(BusinessCustomer,data.customer_id): raise HTTPException(404,"Cliente não encontrado")
    if data.status not in ("active","paused","cancelled","expired"): raise HTTPException(400,"Estado inválido")
    x=Subscription(customer_id=data.customer_id,plan=data.plan,status=data.status,ends_at=data.ends_at)
    db.add(x);db.commit();db.refresh(x);return {"id":x.id}
@app.get("/admin/releases",dependencies=[Depends(admin)])
def releases(db:Session=Depends(get_db)):
    return [{"id":x.id,"version":x.version,"channel":x.channel,"download_url":x.download_url,"sha256":x.sha256,"notes":x.notes,"mandatory":x.mandatory,"active":x.active} for x in db.scalars(select(SoftwareRelease).order_by(SoftwareRelease.id.desc())).all()]
@app.post("/admin/releases",dependencies=[Depends(admin)])
def add_release(data:ReleaseIn,db:Session=Depends(get_db)):
    if data.download_url and not data.download_url.startswith("https://"): raise HTTPException(400,"URL de download deve usar HTTPS")
    if data.sha256 and (len(data.sha256)!=64 or any(c not in "0123456789abcdefABCDEF" for c in data.sha256)): raise HTTPException(400,"SHA-256 inválido")
    x=SoftwareRelease(**data.model_dump());db.add(x)
    try: db.commit()
    except Exception:
      db.rollback();raise HTTPException(409,"Esta versão já existe")
    db.refresh(x);return {"id":x.id,"version":x.version}
@app.get("/updates/latest")
def latest_release(channel:str="stable",db:Session=Depends(get_db)):
    x=db.scalar(select(SoftwareRelease).where(SoftwareRelease.active==True,SoftwareRelease.channel==channel).order_by(SoftwareRelease.id.desc()))
    if not x: raise HTTPException(404,"Sem versão publicada")
    return {"version":x.version,"download_url":x.download_url,"sha256":x.sha256,"notes":x.notes,"mandatory":x.mandatory}
