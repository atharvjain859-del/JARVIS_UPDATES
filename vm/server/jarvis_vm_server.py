#!/usr/bin/env python3
"""Authenticated persistent JARVIS VM API. No shell execution endpoints."""
import hmac, json, os, sqlite3, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

DATA_DIR=Path(os.environ.get("JARVIS_DATA_DIR","/var/lib/jarvis"))
DB_PATH=DATA_DIR/"jarvis.sqlite3"
HOST=os.environ.get("JARVIS_BIND","0.0.0.0")
PORT=int(os.environ.get("JARVIS_PORT","8765"))
TOKEN=os.environ.get("JARVIS_API_TOKEN","")
LOCK=threading.RLock()
MAX_BODY=1_000_000

def db_connect():
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(DB_PATH,timeout=15)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    return db

def initialise():
    with db_connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS memory(id TEXT PRIMARY KEY,created_at REAL NOT NULL,category TEXT NOT NULL,content TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS conversations(id TEXT PRIMARY KEY,created_at REAL NOT NULL,role TEXT NOT NULL,content TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,created_at REAL NOT NULL,updated_at REAL NOT NULL,status TEXT NOT NULL,title TEXT NOT NULL,details TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_mem_time ON memory(created_at);
        CREATE INDEX IF NOT EXISTS idx_conv_time ON conversations(created_at);
        CREATE INDEX IF NOT EXISTS idx_task_status ON tasks(status);
        """)

class Handler(BaseHTTPRequestHandler):
    server_version="JARVIS-VM/0.1"
    def log_message(self,fmt,*args):
        print("%s - %s"%(self.log_date_time_string(),fmt%args))
    def reply(self,status,obj):
        raw=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(raw)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(raw)
    def auth(self):
        return bool(TOKEN) and hmac.compare_digest(self.headers.get("Authorization",""),"Bearer "+TOKEN)
    def body(self):
        n=int(self.headers.get("Content-Length","0"))
        if n<0 or n>MAX_BODY: raise ValueError("Request body too large")
        data=json.loads(self.rfile.read(n).decode("utf-8"))
        if not isinstance(data,dict): raise ValueError("JSON object required")
        return data
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/health": return self.reply(200,{"service":"jarvis-vm","status":"ok","version":"0.1"})
        if not self.auth(): return self.reply(401,{"error":"unauthorised"})
        tables={"/v1/memory":("memory","id,created_at,category,content"),"/v1/conversations":("conversations","id,created_at,role,content"),"/v1/tasks":("tasks","id,created_at,updated_at,status,title,details")}
        if path not in tables: return self.reply(404,{"error":"not_found"})
        table,cols=tables[path]
        with LOCK,db_connect() as db: rows=db.execute(f"SELECT {cols} FROM {table} ORDER BY created_at DESC LIMIT 500").fetchall()
        return self.reply(200,{"items":[dict(r) for r in rows]})
    def do_POST(self):
        if not self.auth(): return self.reply(401,{"error":"unauthorised"})
        try: data=self.body()
        except Exception as e: return self.reply(400,{"error":str(e)})
        path=urlparse(self.path).path; now=time.time(); item=str(uuid.uuid4())
        if path=="/v1/memory":
            content=str(data.get("content","")).strip(); category=str(data.get("category","general")).strip()[:80] or "general"
            if not content or len(content)>12000: return self.reply(400,{"error":"content must be 1-12000 characters"})
            sql="INSERT INTO memory VALUES(?,?,?,?)"; values=(item,now,category,content)
        elif path=="/v1/conversations":
            role=str(data.get("role","")); content=str(data.get("content","")).strip()
            if role not in ("user","assistant","system") or not content or len(content)>30000: return self.reply(400,{"error":"valid role and 1-30000 character content required"})
            sql="INSERT INTO conversations VALUES(?,?,?,?)"; values=(item,now,role,content)
        elif path=="/v1/tasks":
            title=str(data.get("title","")).strip(); details=str(data.get("details","")).strip()
            if not title or len(title)>300 or len(details)>12000: return self.reply(400,{"error":"title and details length invalid"})
            sql="INSERT INTO tasks VALUES(?,?,?,?,?,?)"; values=(item,now,now,"open",title,details)
        elif path.startswith("/v1/actions"):
            return self.reply(501,{"error":"No shell/action execution endpoint is installed; use reviewed typed actions"})
        else: return self.reply(404,{"error":"not_found"})
        with LOCK,db_connect() as db: db.execute(sql,values)
        return self.reply(201,{"id":item,"created_at":now})
    def do_PATCH(self):
        if not self.auth(): return self.reply(401,{"error":"unauthorised"})
        path=urlparse(self.path).path
        if not path.startswith("/v1/tasks/"): return self.reply(404,{"error":"not_found"})
        try: data=self.body()
        except Exception as e: return self.reply(400,{"error":str(e)})
        status=str(data.get("status",""))
        if status not in ("open","in_progress","completed","cancelled"): return self.reply(400,{"error":"invalid status"})
        task=path.rsplit("/",1)[-1]
        with LOCK,db_connect() as db: cur=db.execute("UPDATE tasks SET status=?,updated_at=? WHERE id=?",(status,time.time(),task))
        if not cur.rowcount: return self.reply(404,{"error":"task_not_found"})
        return self.reply(200,{"id":task,"status":status})

def main():
    if len(TOKEN)<32: raise SystemExit("Set JARVIS_API_TOKEN to a random secret of at least 32 characters.")
    initialise()
    server=ThreadingHTTPServer((HOST,PORT),Handler)
    print(f"JARVIS VM API listening on {HOST}:{PORT}")
    server.serve_forever()
if __name__=="__main__": main()
