# Linkedge Prototype (React + FastAPI)

This repository contains a **full-stack prototype** for Linkedge:

- **Frontend:** React (Vite)
- **Backend:** Python (FastAPI)

The app demonstrates:
- 3-sided marketplace experience (Investors, Startups, Consumers)
- Financial survivability analysis (quarterly)
- Founder credibility scoring with adjustable demo inputs
- Business valuation engine
- Financial-document inconsistency detection
- Intelligent investor-startup matchmaking
- Visibility engine (best businesses / hot now)
- Live-style sector ticker
- Market demand validation

---

## 1) Folder structure

```txt
bp-linkedge/
  backend/
    app/
      main.py
    requirements.txt
  frontend/
    src/
      App.jsx
      main.jsx
      styles.css
    index.html
    package.json
  .gitignore
  README.md
```

---

## 2) Dependencies to install

### Backend
From project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### Frontend
From project root:

```bash
cd frontend
npm install
```

---

## 3) Run the project

Open **two terminals**.

### Terminal A (backend)

```bash
source .venv/bin/activate
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal B (frontend)

```bash
cd frontend
npm run dev -- --host 0.0.0.0 --port 5173
```

Then open: `http://localhost:5173`

---

## 4) API endpoints (demo)

- `GET /api/health`
- `POST /api/analytics/survivability`
- `POST /api/analytics/founder-credibility`
- `POST /api/analytics/valuation`
- `POST /api/analytics/inconsistencies`
- `POST /api/analytics/matchmaking`
- `GET /api/analytics/visibility`
- `GET /api/analytics/market-demand`

These endpoints use **explainable weighted scoring** for prototype demonstration and can be replaced by production ML models.
