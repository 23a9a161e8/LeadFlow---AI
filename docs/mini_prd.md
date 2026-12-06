# Mini PRD — LeadFlow AI

## Users
- Sales coordinator: wants one clean queue of enquiries and reasons for priority.
- Business owner: wants hot enquiries contacted quickly without losing oversight.
- Human reviewer: handles sensitive, ambiguous or low-confidence cases.

## Problem
Enquiries arrive through separate channels. Manual reading and copying causes delays, inconsistent qualification and missed high-intent prospects.

## Proposed product
A webhook-based intake service that normalizes channel payloads, extracts qualification fields, scores leads, stores CRM history and selects a safe next action.

## Automation vs human control
Automated: capture, normalization, deduplication, extraction, rule-based scoring, low-risk templated follow-up simulation and nurture parking.
Human: complaints, legal threats, abusive/sensitive cases, explicit requests for a person, low-confidence cases, final consultation confirmation and exceptions.

## Success metrics
- Speed-to-lead: time from webhook receipt to first permitted action.
- Hot-lead recall: fraction of labelled hot leads classified hot.
- Handover acceptance: fraction of handovers accepted by a human owner.
- Duplicate rate: duplicate records prevented / duplicate events received.
- Message safety: zero messages after opt-out.
- Follow-up conversion: replies or meetings per contacted lead (requires production data).

## Risks and mitigations
- Incorrect extraction: schema validation, retries, fallback and confidence-based handover.
- Prompt injection: treat lead text as untrusted; score in code.
- Duplicate messages: event idempotency and CRM dedupe.
- Privacy: synthetic test data, minimal fields, masked logs in production.
- False availability claims: invitation asks for preferred times; human confirms calendar availability.

## Out of scope for prototype
Real Meta API integration, actual message delivery, calendar booking, authentication and production deployment.
