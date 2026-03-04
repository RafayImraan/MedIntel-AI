# Architecture Notes

## Privacy-first strategy
- Keep PHI only in encrypted DB fields
- Use short-lived signed URLs for report downloads
- Add role-based policy checks per endpoint
- Keep inference and storage logs for auditability

## Scalability
- Stateless API containers behind load balancer
- Model artifact registry + versioned predictions
- Async processing queue for large PDF batches
