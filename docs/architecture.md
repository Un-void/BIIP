# BIIP — Architecture

The Border Identity Intelligence Platform (BIIP) is designed as a hybrid offline-first AI application.

## Core Flow
1. **Officer Capture**: Document and face images are captured at the terminal.
2. **Local AI Inference**: Fast OCR, MRZ parsing, and face embeddings run locally on the edge hardware (no network required).
3. **Graph Construction**: The `IdentityGraphBuilder` connects fields across multiple documents to find contradictions.
4. **Evidence Atomization**: Every check (OCR confidence, expiration, watchlist hit, liveness) is converted into a standardized `EvidenceAtom`.
5. **Fusion Engine**: Atoms are aggregated using a weighted additive model to generate the final Explainable Recommendation.

## Offline-First Design
- **Local DB**: SQLite used for local staging.
- **Freshness Service**: Differentiates between `VERIFIED_FRESH` (recent API check), `VERIFIED_STALE` (using cached local watchlist), and `UNAVAILABLE`.
- **Sync Queue**: All results, atoms, and audit logs are queued in `SyncQueueItem` and background-synced to the central SIH server when connectivity is restored.
