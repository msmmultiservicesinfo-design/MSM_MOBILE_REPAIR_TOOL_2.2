import sqlite3
from datetime import datetime
from core.paths import user_data_dir

DB = user_data_dir() / "database" / "msm_business.db"

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    c.execute("PRAGMA journal_mode=WAL")
    c.executescript("""
    CREATE TABLE IF NOT EXISTS customers(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT,
      email TEXT, address TEXT, notes TEXT, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS orders(
      id INTEGER PRIMARY KEY AUTOINCREMENT, order_no TEXT UNIQUE NOT NULL,
      customer_id INTEGER, brand TEXT, model TEXT, serial TEXT, issue TEXT NOT NULL,
      diagnosis TEXT, service TEXT, status TEXT NOT NULL DEFAULT 'Recebido',
      estimate REAL DEFAULT 0, final_cost REAL DEFAULT 0, technician TEXT,
      received_at TEXT NOT NULL, due_at TEXT, completed_at TEXT,
      FOREIGN KEY(customer_id) REFERENCES customers(id));
    CREATE TABLE IF NOT EXISTS firmware(
      id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, model TEXT NOT NULL,
      region TEXT, build TEXT, android_version TEXT, security_patch TEXT,
      source_url TEXT, checksum TEXT, notes TEXT, verified INTEGER DEFAULT 0,
      created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS device_catalog(
      id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, model TEXT NOT NULL,
      model_code TEXT, chipset TEXT, region TEXT, notes TEXT,
      UNIQUE(brand,model_code,region));
    CREATE TABLE IF NOT EXISTS service_log(
      id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER, event TEXT NOT NULL,
      details TEXT, created_at TEXT NOT NULL,
      FOREIGN KEY(order_id) REFERENCES orders(id));
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
    """)
    c.commit()
    return c

def add_customer(name,phone="",email="",address="",notes=""):
    with connect() as c:
        c.execute("INSERT INTO customers(name,phone,email,address,notes,created_at) VALUES(?,?,?,?,?,?)",
        (name,phone,email,address,notes,datetime.now().isoformat(timespec="minutes")))

def customers():
    with connect() as c: return c.execute("SELECT * FROM customers ORDER BY name").fetchall()

def add_order(customer_id,brand,model,serial,issue,diagnosis,service,estimate,technician):
    now=datetime.now().isoformat(timespec="minutes")
    with connect() as c:
        no="MSM-"+datetime.now().strftime("%y%m%d-%H%M%S-%f")[:19]
        cur=c.execute("""INSERT INTO orders(order_no,customer_id,brand,model,serial,issue,diagnosis,service,estimate,technician,received_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(no,customer_id,brand,model,serial,issue,diagnosis,service,float(estimate or 0),technician,now))
        c.execute("INSERT INTO service_log(order_id,event,details,created_at) VALUES(?,?,?,?)",(cur.lastrowid,"Ordem criada",issue,now))
        return no

def orders():
    with connect() as c:
        return c.execute("""SELECT o.*,COALESCE(c.name,'Cliente não associado') customer
        FROM orders o LEFT JOIN customers c ON c.id=o.customer_id ORDER BY o.id DESC""").fetchall()

def update_order_status(order_id,status):
    now=datetime.now().isoformat(timespec="minutes")
    with connect() as c:
        c.execute("UPDATE orders SET status=?, completed_at=CASE WHEN ?='Concluído' THEN ? ELSE completed_at END WHERE id=?",
                  (status,status,now,order_id))
        c.execute("INSERT INTO service_log(order_id,event,details,created_at) VALUES(?,?,?,?)",
                  (order_id,"Estado atualizado",status,now))

def add_firmware(brand,model,region,build,android,patch,url,checksum,notes,verified):
    with connect() as c:
        c.execute("""INSERT INTO firmware(brand,model,region,build,android_version,security_patch,source_url,checksum,notes,verified,created_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(brand,model,region,build,android,patch,url,checksum,notes,int(verified),datetime.now().isoformat(timespec="minutes")))

def firmwares():
    with connect() as c: return c.execute("SELECT * FROM firmware ORDER BY brand,model,region").fetchall()

def import_catalog_csv(path):
    import csv
    count=0
    with open(path,encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            brand=(row.get("brand") or "").strip(); model=(row.get("model") or "").strip()
            if not brand or not model: continue
            with connect() as c:
                before=c.total_changes
                c.execute("""INSERT OR IGNORE INTO device_catalog(brand,model,model_code,chipset,region,notes)
                VALUES(?,?,?,?,?,?)""",(brand,model,row.get("model_code",""),row.get("chipset",""),row.get("region",""),row.get("notes","")))
                count += c.total_changes-before
    return count

def catalog_search(term=""):
    with connect() as c:
        q="%"+term+"%"
        return c.execute("""SELECT * FROM device_catalog WHERE brand LIKE ? OR model LIKE ? OR model_code LIKE ?
        ORDER BY brand,model LIMIT 2000""",(q,q,q)).fetchall()

def stats():
    with connect() as c:
        return {k:c.execute(sql).fetchone()[0] for k,sql in {
        "customers":"SELECT COUNT(*) FROM customers","orders":"SELECT COUNT(*) FROM orders",
        "open":"SELECT COUNT(*) FROM orders WHERE status NOT IN ('Concluído','Entregue','Cancelado')",
        "firmware":"SELECT COUNT(*) FROM firmware","models":"SELECT COUNT(*) FROM device_catalog"}.items()}
