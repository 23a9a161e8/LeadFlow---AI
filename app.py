from fastapi import FastAPI, HTTPException
from leadflow.workflow import process_lead
from leadflow.db import init_db, list_leads, get_lead, mark_optout

app=FastAPI(title="LeadFlow AI",version="1.0.0")
@app.on_event("startup")
def startup(): init_db()

@app.get("/health")
def health(): return {"status":"ok"}

@app.post("/webhook/instagram")
def instagram(payload: dict):
    payload["source"]="instagram"
    try: return process_lead(payload,event_id=payload.get("event_id"))
    except Exception as e: raise HTTPException(400,str(e))

@app.post("/webhook/website")
def website(payload: dict):
    payload["source"]="website"
    try: return process_lead(payload,event_id=payload.get("event_id"))
    except Exception as e: raise HTTPException(400,str(e))

@app.get("/leads")
def leads(): return list_leads()

@app.get("/leads/{lead_id}")
def lead(lead_id: str):
    item=get_lead(lead_id)
    if not item: raise HTTPException(404,"Lead not found")
    return item

@app.post("/leads/{lead_id}/opt-out")
def opt_out(lead_id: str):
    if not get_lead(lead_id): raise HTTPException(404,"Lead not found")
    mark_optout(lead_id)
    return {"status":"Opted-out"}
