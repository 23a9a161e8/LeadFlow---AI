# Lead scoring rubric (0–100)

| Signal | Points | Why it matters |
|---|---:|---|
| Specific service need | +25 | Shows a real problem the services business can solve |
| Budget stated | +25 | Indicates commercial readiness |
| Near-term timeline | +25 | Urgency predicts likelihood of a near-term conversation |
| Later/unspecified timeline | +15 | Interest exists, urgency is weaker |
| Decision-maker signal | +15 | Reduces risk of a long internal approval cycle |
| Explicit purchase intent | +10 | Distinguishes enquiry from casual browsing |
| Student/free assignment/job-seeker/non-buyer | −35 | Usually outside the paying customer profile |

Thresholds: v2 Hot >=75; Warm >=30; Cold <30. v1 comparison uses Hot >=65 and Warm >=25.
Scores are capped at 100 and floored at 0.

## Routing overrides
- Opt-out: immediately mark Opted-out and suppress all messages.
- Complaint, legal threat, abusive/sensitive content or request for human: human handover.
- Confidence below 0.60: human handover.
- Hot: send a constrained consultation invitation asking for preferred time; no availability is promised.
- Warm: ask only for missing budget/timeline details; maximum two automated warm follow-ups.
- Cold: park in nurture; no high-pressure message.

## Confidence
Heuristic confidence reflects completeness of four fields (need, budget, timeline, decision-maker). It is not a calibrated probability. Missing details lower confidence; if the model is uncertain, route to a human or ask a clarifying question rather than overstate readiness.

## Why this fits a services business
Service purchases usually require a defined problem, a budget range, a timeline and access to a decision-maker. These signals are explainable to sales staff and can be adjusted from historical conversion data. Human override remains available for exceptions.
