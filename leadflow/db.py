import json, os, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = os.getenv("DATABASE_PATH", "leadflow.db")

def now():
    return datetime.now(timezone.utc).isoformat()

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS leads (
            id TEXT PRIMARY KEY, dedupe_key TEXT UNIQUE, source TEXT, external_id TEXT,
            name TEXT, email TEXT, phone TEXT, message TEXT, qualification TEXT,
            score TEXT, status TEXT, owner TEXT, created_at TEXT, updated_at TEXT,
            automated_messages INTEGER DEFAULT 0, opted_out INTEGER DEFAULT 0)""")
        c.execute("""CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id TEXT, event TEXT,
            details TEXT, created_at TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS error_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id TEXT, stage TEXT,
            error TEXT, attempts INTEGER DEFAULT 0, created_at TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS webhook_events (
            event_key TEXT PRIMARY KEY, lead_id TEXT, created_at TEXT)""")

def dedupe_key(email, phone, external_id, source):
    if email: return "email:" + email.strip().lower()
    if phone: return "phone:" + "".join(ch for ch in phone if ch.isdigit())
    if external_id: return f"{source}:{external_id}"
    return None

def log(lead_id, event, details=""):
    with connect() as c:
        c.execute("INSERT INTO activity(lead_id,event,details,created_at) VALUES(?,?,?,?)",
                  (lead_id, event, details, now()))

def add_error(lead_id, stage, error):
    with connect() as c:
        c.execute("INSERT INTO error_queue(lead_id,stage,error,created_at) VALUES(?,?,?,?)",
                  (lead_id, stage, str(error)[:1000], now()))

def create_or_get_lead(data):
    key = dedupe_key(data.get("email"), data.get("phone"), data.get("external_id"), data["source"])
    with connect() as c:
        if key:
            row = c.execute("SELECT * FROM leads WHERE dedupe_key=?", (key,)).fetchone()
            if row:
                log(row["id"], "duplicate_merged", f"Incoming source={data['source']}")
                return row["id"], False
        lead_id = str(uuid.uuid4())
        c.execute("""INSERT INTO leads(id,dedupe_key,source,external_id,name,email,phone,message,
                   status,owner,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
                  (lead_id,key,data["source"],data.get("external_id"),data.get("name"),
                   data.get("email"),data.get("phone"),data["message"],"New","Unassigned",now(),now()))
        log(lead_id, "captured", f"source={data['source']}")
        return lead_id, True

VALID = {
 "New": {"Qualifying","Handed Over","Opted-out"},
 "Qualifying": {"Scored","Handed Over","Opted-out"},
 "Scored": {"Follow-up Sent","Handed Over","Closed","Opted-out"},
 "Follow-up Sent": {"Handed Over","Closed","Opted-out"},
 "Handed Over": {"Closed","Opted-out"},
 "Closed": set(), "Opted-out": set()
}

def transition(lead_id, target):
    with connect() as c:
        row = c.execute("SELECT status FROM leads WHERE id=?", (lead_id,)).fetchone()
        if not row: raise ValueError("Lead not found")
        if target not in VALID.get(row["status"], set()):
            raise ValueError(f"Invalid transition: {row['status']} -> {target}")
        c.execute("UPDATE leads SET status=?,updated_at=? WHERE id=?", (target,now(),lead_id))
    log(lead_id, "status_changed", target)

def save_analysis(lead_id, qualification, score):
    with connect() as c:
        c.execute("UPDATE leads SET qualification=?,score=?,updated_at=? WHERE id=?",
                  (qualification.model_dump_json(),score.model_dump_json(),now(),lead_id))
    log(lead_id,"qualified_and_scored",score.model_dump_json())

def get_lead(lead_id):
    with connect() as c:
        r=c.execute("SELECT * FROM leads WHERE id=?",(lead_id,)).fetchone()
        return dict(r) if r else None

def list_leads():
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM leads ORDER BY created_at DESC").fetchall()]

def record_message(lead_id):
    with connect() as c:
        c.execute("UPDATE leads SET automated_messages=automated_messages+1,updated_at=? WHERE id=?",(now(),lead_id))

def mark_optout(lead_id):
    with connect() as c:
        c.execute("UPDATE leads SET opted_out=1,updated_at=? WHERE id=?",(now(),lead_id))
    row=get_lead(lead_id)
    if row and row["status"] != "Opted-out":
        transition(lead_id,"Opted-out")
    log(lead_id,"opt_out","Automated messaging disabled")
