# BIIP — Demo Scenarios

We provide several deterministic demo scenarios that bypass real OCR/Face models for consistent SIH judging.

Set `USE_MOCK_AI=true` in `.env` to enable these scenarios.

1. **Genuine Traveler**: All documents match, liveness passes, clear watchlist.
2. **Altered DOB**: Visa DOB differs from Passport DOB by one digit.
3. **Impostor**: Live face capture fails to match document photo embedding.
4. **Offline Mode**: Network is down; verification falls back to stale cache with warnings.
