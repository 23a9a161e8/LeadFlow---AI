import hashlib, json, os
from .schemas import LeadInput
from .db import init_db, create_or_get_lead, get_lead, transition, save_analysis, log, record_message, mark_optout, add_error
from .agent import extract_qualification, score_lead

MAX_AUTO_MESSAGES=int(os.getenv("MAX_AUTO_MESSAGES","2"))

def normalize(payload):
    # Both adapters map to the same canonical schema.
    if payload.get("source")=="instagram":
        return LeadInput(source="instagram",external_id=payload.get("ig_user_id") or payload.get("id"),
            name=payload.get("username") or payload.get("name"),email=payload.get("email"),
            phone=payload.get("phone"),message=payload.get("text") or payload.get("message",""),
            received_at=payload.get("timestamp"))
    return LeadInput(source="website",external_id=payload.get("submission_id") or payload.get("id"),
        name=payload.get("full_name") or payload.get("name"),email=payload.get("email"),
        phone=payload.get("phone"),message=payload.get("message") or payload.get("requirements",""),
        received_at=payload.get("submitted_at"))

def build_action(row, q, score):
    if q.opt_out: return "opted_out", None
    if q.sensitive or q.complaint_or_legal or score.confidence < .60:
        return "human_handover", "A team member will review your enquiry and respond."
    if score.label=="Hot":
        return "consultation_invitation", "Thanks for sharing your requirements. We'd be happy to discuss them. Please reply with a suitable day and time for a consultation; our team will confirm availability."
    if score.label=="Warm":
        return "personalized_followup", f"Thanks for your interest in {q.need or 'our services'}. Could you share your expected budget and preferred timeline so our team can suggest the right next step?"
    return "nurture_parked", None

def process_lead(payload, variant="v2", event_id=None):
    init_db()
    lead=normalize(payload)
    event_key=event_id or hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
    # Event idempotency checked before processing.
    from .db import connect, now
    with connect() as c:
        seen=c.execute("SELECT lead_id FROM webhook_events WHERE event_key=?",(event_key,)).fetchone()
        if seen:
            return {"lead_id":seen["lead_id"],"duplicate_event":True,"action":"no_op"}
    data=lead.model_dump()
    lead_id,created=create_or_get_lead(data)
    if not created:
        with connect() as c: c.execute("INSERT OR IGNORE INTO webhook_events VALUES(?,?,?)",(event_key,lead_id,now()))
        return {"lead_id":lead_id,"duplicate_lead":True,"action":"merged"}
    try:
        transition(lead_id,"Qualifying")
        q=extract_qualification(lead.message,lead.name,lead.email,lead.phone,variant)
        if q.opt_out:
            mark_optout(lead_id)
            action="opted_out"; msg=None
            score=score_lead(q,lead.message,variant)
        else:
            score=score_lead(q,lead.message,variant)
            save_analysis(lead_id,q,score)
            transition(lead_id,"Scored")
            action,msg=build_action(get_lead(lead_id),q,score)
            row=get_lead(lead_id)
            if action in ("human_handover","consultation_invitation"):
                transition(lead_id,"Handed Over" if action=="human_handover" else "Follow-up Sent")
            elif action=="personalized_followup":
                if row["automated_messages"] < MAX_AUTO_MESSAGES and not row["opted_out"]:
                    record_message(lead_id); transition(lead_id,"Follow-up Sent")
                else: action="message_limit_reached"; msg=None
            else:
                pass
        if msg:
            # Demo delivery is deliberately simulated and logged, not sent to a real person.
            log(lead_id,"simulated_message",msg)
        else: log(lead_id,"routed",action)
        with connect() as c: c.execute("INSERT OR IGNORE INTO webhook_events VALUES(?,?,?)",(event_key,lead_id,now()))
        return {"lead_id":lead_id,"created":created,"qualification":q.model_dump(),
                "score":score.model_dump(),"action":action,"message":msg}
    except Exception as e:
        add_error(lead_id,"workflow",e)
        try: transition(lead_id,"Handed Over")
        except Exception: pass
        return {"lead_id":lead_id,"action":"error_handover","error":str(e)}
