# Architecture

```mermaid
flowchart TD
 A[Instagram DM/comment/form webhook] --> N[Normalize to LeadInput]
 B[Website form webhook] --> N
 N --> D{Duplicate / repeated event?}
 D -- yes --> M[Merge / idempotent no-op]
 D -- no --> DB[(SQLite CRM)]
 DB --> Q[Qualification extractor]
 Q --> V[Pydantic schema validation + retry/fallback]
 V --> S[Deterministic scoring rules]
 S --> G{Guardrails and confidence}
 G -- opt-out --> O[Opted-out; block messages]
 G -- sensitive / low confidence --> H[Human handover]
 G -- Hot --> C[Consultation invitation; simulated]
 G -- Warm --> F[Personalized follow-up; capped]
 G -- Cold --> P[Nurture / parked]
 Q --> L[Audit activity history]
 S --> L
 C --> L
 F --> L
 H --> L
 V -. failure .-> E[Error queue + fallback]
 DB --> CRM[Lead records / CRM API]
```

## Data flow
1. Channel adapters map different payload names into one normalized `LeadInput`.
2. A stable event key prevents processing the same webhook twice.
3. The CRM checks email, phone or channel ID before creating a lead.
4. The extractor produces `Qualification`; Pydantic rejects malformed output.
5. Python scoring and routing enforce business policy outside the prompt.
6. All state changes and outbound-message simulations are recorded in activity history.

## Status transitions
`New -> Qualifying -> Scored -> Follow-up Sent | Handed Over | Closed | Opted-out`
`Qualifying -> Handed Over | Opted-out`
`Follow-up Sent -> Handed Over | Closed | Opted-out`
Invalid transitions raise an exception in code.
