<div align="center">

# RateSpotter

**Reviews of your restaurant in one dashboard (TripAdvisor, Yelp, Google)**

[![Live demo](https://img.shields.io/badge/Live_demo-ratespotter.fly.dev-B85C38?style=for-the-badge)](https://ratespotter.fly.dev)


</div>

---

Get your restaurant reviews from TripAdvisor, Yelp, and Google all in one dashboard. Keep up with your guest feedback, without having to visit multiple sites and having to click many times. 

> **Try it in a few seconds:** open **[ratespotter.fly.dev](https://ratespotter.fly.dev)** and press **Try the demo**. No sign-up needed. It opens a dashboard for a real NYC restaurant with real up-to-date reviews. 

<p align="center">
  <img src="docs/images/landing.png" alt="RateSpotter landing page with a Try the demo button" width="49%">
  <img src="docs/images/dashboard.png" alt="Dashboard showing live Tripadvisor Reviews for Boucherie Union Square" width="49%">
</p>

## Features

- **Review Puller in one dashboard:** get the latest 3 reviews from TripAdvisor, Yelp, and Google. You see their rating, comments, and author. 
- **Find your restaurant by name and ZIP:** registration searches Google Maps, then links the restaurant's page on each Platform automatically.
- **Secure accounts:** Flask-Login sessions, with passwords stored as salted Werkzeug hashes.
- **Resilient refresh:** if a Platform is down or out of quota, its stored Reviews stay on screen instead of disappearing.
- **One-click demo:** a shared demo account lets visitors try the app without registering.

## How it works

```mermaid
flowchart LR
    Owner([👤 Restaurant Owner]) -->|HTTPS| App

    subgraph Fly["Fly.io · Docker"]
        App["Flask + Gunicorn<br/>routes · Flask-Login"]
        RM["ReviewManager<br/>one per Platform"]
        App --> RM
    end

    RM -->|Google Maps Reviews| Serp[(SerpApi)]
    RM -->|Yelp Reviews| Serp
    RM -->|Tripadvisor Reviews| Serp
    App -->|accounts| DB[(MongoDB Atlas)]
    RM -->|stored Reviews| DB
```

When an Owner opens the dashboard, each Platform is **Refreshed** once:

```mermaid
sequenceDiagram
    participant D as Dashboard
    participant RM as ReviewManager
    participant API as SerpApi
    participant DB as MongoDB

    D->>RM: open dashboard
    RM->>API: fetch newest Reviews (1 call per Platform)
    alt fetch failed or empty
        RM-->>D: keep the stored Reviews
    else newest Review is new
        RM->>DB: replace stored Reviews
        RM-->>D: show fresh Reviews
    end
```

The Reviews stay cached in memory for the rest of the session, so reloading the dashboard makes no further API calls.

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Flask (blueprints), Flask-Login, Werkzeug security, Gunicorn |
| Data | MongoDB Atlas (accounts, plus one Review collection per Owner) |
| Integrations | SerpApi: Google Maps, Yelp and Tripadvisor engines |
| Frontend | Jinja2 templates, CSS |
| Infrastructure | Docker, Fly.io, an interactive Bash deploy wizard |
| Testing | pytest, mongomock, mocked Platform APIs (no keys or quota needed) |


## 🚀 Run it locally

1. Clone and install:
   ```sh
   git clone https://github.com/algoradix/RateSpotter.git
   cd RateSpotter

   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements-dev.txt
   ```

2. Create a `.env` file (the deploy wizard writes it for you):
   ```sh
   # Flask
   FLASK_SECRET_KEY=

   # APIs
   serp_api_k=

   # Database (MongoDB Atlas)
   mongo_user=
   mongo_pw=
   mongo_host=          # e.g. ratespotter-cluster.abc123.mongodb.net
   auth_db=auth_db
   user_credentials=user_credentials
   ```

3. Run it:
   ```sh
   python3 main.py      # http://localhost:8080
   ```

4. Create the demo account (once per database; 3 SerpApi searches):
   ```sh
   python -m scripts.seed_demo
   ```

## Tests

The tests use an in-memory database and mocked Platforms, so they need no keys and spend no API quota:

```sh
pytest
```

## Deploy

```sh
scripts/deploy_wizard.sh
```

The wizard walks through every manual step: MongoDB Atlas (free M0), the SerpApi key, Fly.io secrets and deploy, and seeding the demo. The app runs on one always-on `shared-cpu-1x` 256 MB machine in `iad` (about $2/month). To redeploy after code changes, run `fly deploy`.

## 📜 History

- **2024:** built with Flask and MongoDB, and deployed on Google Cloud Run.
- **December 2026:** revived as a live demo on Fly.io. Tripadvisor had retired its Content API, so all three Platforms moved to SerpApi. The revival also added the one-click demo, a test suite, and a fix so a failed fetch no longer wipes stored Reviews.

Known limitations, each with a possible fix, are listed in [docs/known-issues.md](docs/known-issues.md). Domain terms are defined in [GLOSSARY.md](GLOSSARY.md).

