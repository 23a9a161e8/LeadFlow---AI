# Reflection

This prototype demonstrates an end-to-end workflow with channel normalization, structured qualification, explainable scoring, persistence, duplicate handling, status validation, audit history, routing and a synthetic evaluation harness. It deliberately simulates outbound messages so that no real person is contacted during testing.

The main limitation is that confidence is heuristic rather than statistically calibrated, and the local fallback extractor is intentionally lightweight. The optional LLM path improves language understanding but adds provider latency, cost and operational dependency. Cost per lead should be measured from actual token usage and provider pricing; this prototype does not fabricate a cost estimate. Average local latency is measured by the evaluation script.

Next steps would be a durable task queue with exponential backoff, Supabase/Postgres, verified email/WhatsApp delivery, a calendar availability integration, multilingual evaluation, model tracing, calibration against actual sales outcomes and a human feedback loop. Production use would also require authentication, role-based access, retention policies and privacy review.
