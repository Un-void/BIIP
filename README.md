# BIIP - Border Identity Intelligence Platform
Smart India Hackathon 2026 — Offline-First, Person-Centric Border Identity Screening

## Overview
BIIP is an officer-assistance platform for border checkpoints that connects document, biometric, consistency, journey/status, and authoritative-data evidence into an explainable screening recommendation.

## Core Innovation
*   **Person-Centric Cross-Document Identity Graph**: Connects Passport ↔ Visa ↔ National ID ↔ Driving Licence ↔ Face ↔ Permit ↔ Travel Events
*   **Explainable Evidence Fusion**: Additive evidence trail with signed contributions, not a black-box score
*   **Offline-First, Freshness-Aware Verification**: Distinguishes VERIFIED_FRESH / VERIFIED_STALE / UNAVAILABLE / CONFIRMED_ADVERSE

**Note:** The system is an OFFICER-ASSISTANCE PLATFORM. It does NOT autonomously make immigration decisions.

## Quick Start
Set up the backend (FastAPI) and frontend (React). Make sure to copy `.env.example` to `.env` first.

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/Scripts/activate # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Demo Credentials
*   **Badge**: `DEMO001`
*   **Password**: `demo1234`
*(Seed this by hitting `POST /api/auth/seed-demo-officer` via Swagger at `http://localhost:8000/docs`)*
