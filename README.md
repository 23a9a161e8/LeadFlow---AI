# LeadFlow AI — Agentic Lead Qualification & Automation

A take-home prototype for the Prewise AI Engineer Intern evaluation assignment.

## What it does
- Accepts Instagram-style and website-style webhook payloads.
- Normalizes both into one Pydantic schema.
- Extracts need, budget, timeline, decision-maker and safety/opt-out signals.
- Uses Pydantic validation and an optional OpenAI JSON-mode extractor with a deterministic fallback.
- Scores leads with explicit Python rules (Hot/Warm/Cold).
- Persists leads, status, activity history and errors in SQLite.
- Deduplicates by email, then phone, then source/external ID; supports event idempotency.
- Routes hot leads to a simulated consultation invitation, warm leads to a simulated follow-up, cold leads to nurture/park, and sensitive/low-confidence cases to human handover.
- Includes a 30-case labelled synthetic evaluation set and a repeatable evaluation script.

## Quick start
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows; on macOS/Linux use: cp .env.example .env
uvicorn app:app --reload
```
Open http://127.0.0.1:8000/docs.

## Try the two sources
Instagram:
```bash
curl -X POST http://127.0.0.1:8000/webhook/instagram -H "Content-Type: application/json" -d "{\"event_id\":\"ig-001\",\"ig_user_id\":\"u-1\",\"username\":\"Asha\",\"email\":\"asha@example.test\",\"text\":\"I am the founder. Need website development, budget ₹2 lakh, this week.\"}"
```
Website:
```bash
curl -X POST http://127.0.0.1:8000/webhook/website -H "Content-Type: application/json" -d "{\"event_id\":\"web-001\",\"submission_id\":\"f-1\",\"full_name\":\"Ravi\",\"email\":\"ravi@example.test\",\"requirements\":\"Interested in a chatbot for my business.\"}"
```

## Optional LLM
Set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in `.env`. The extractor requests JSON output and validates it with Pydantic. If the provider is unavailable or output fails validation twice, the system falls back to deterministic extraction and records an error. The default demo mode requires no paid API.

## Evaluation
```bash
python evaluate.py
```
This writes `evaluation_results.json` with accuracy, confusion matrix, per-class precision/recall/F1, hot recall and average latency. The same labelled cases are evaluated under two scoring prompt/rule configurations (`v1` and `v2`). The local fallback is deterministic; when using an LLM, results may vary and should be recorded with model/version metadata. Do not present unrun metrics as measured results.

## Architecture and design
See `docs/architecture.md`, `docs/scoring_rubric.md`, `docs/prompt_pack.md`, `docs/mini_prd.md`, `docs/reflection.md`.

## Assumptions
- Synthetic data only; no real personal data is used.
- No real Instagram API or email/WhatsApp delivery is configured. Webhooks and outbound messages are simulated and logged.
- A consultation invitation asks the lead for a suitable time; it does not claim live calendar availability or book a meeting.
- Maximum automated warm follow-ups default to two. Hot invitations are one logged action in this prototype.
- Opt-out and sensitive cases override ordinary lead scoring/routing.
- SQLite is used for portability; Supabase can replace it in production.
- Confidence is a heuristic confidence indicator, not a statistically calibrated probability.
- Email is the primary dedupe key, then normalized phone, then channel-specific external ID.

## AI-assistant disclosure
AI coding assistance was used to scaffold and review portions of this prototype. The author should review, run, test and be able to explain every component before submission.

## Known limitations / next steps
Add persistent retry workers, provider-specific rate limiting, verified email/WhatsApp delivery, calendar integration, richer multilingual extraction, calibrated confidence, role-based CRM access and human-outcome feedback.
