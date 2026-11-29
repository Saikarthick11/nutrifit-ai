# USDA outage protection

Implemented 28 November 2026.

- Search responses and food details persist in the application database's new `usda_cache` table. Fresh cache TTL is 24 hours; a failed live lookup may fall back to a stored response up to 30 days old. Older/missing cache entries still return an error. Responses retain retrieval time and stale/fresh provenance. No API keys are stored in the cache.
- Food review displays when a saved USDA record is used. Selection still requires the user to review food identity and portion. Existing one-retry behavior remains for transient upstream failures; there is no unlimited retry loop.
- “Save with nutrition pending” explicitly confirms a complete meal description without requiring every food's nutrition. It cannot bypass missing quantities, units, dates or workout duration. Both all-pending and partly reviewed meals are supported.
- Pending nutrition is derived from absent per-food nutrition entries. Journal labels and missing-value counts distinguish these from zero nutrients. Known totals include only reviewed nutrition. Comparisons remain incomplete until values are available.
- Open Dashboard / Journal → Edit this entry to add missing nutrition later. Confirmation updates the existing record atomically; retries do not duplicate it. Pending meals cannot become reusable meal shortcuts until nutrition is completed.
- Cache failures do not block a live request. A working application database is still required to save records. This is external-service outage protection, not offline-browser storage.
- There is no background automatic completion: matching and portion selection remain user-reviewed.

Validation covers persistent cache reuse, stale fallback, expiry, absent cache, cached selection through API, pending saves, partial/mixed entries, read-only summaries, missing-field guards, completion through editing and idempotent save.
