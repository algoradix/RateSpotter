<div align="center">

# ⭐ RateSpotter

**Every review of your restaurant, from Google, Yelp and Tripadvisor, on one dashboard.**

[![Live demo](https://img.shields.io/badge/Live_demo-ratespotter.fly.dev-B85C38?style=for-the-badge)](https://ratespotter.fly.dev)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB_Atlas-47A248?logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Fly.io](https://img.shields.io/badge/Fly.io-8B5CF6?logo=flydotio&logoColor=white)
![pytest](https://img.shields.io/badge/tested_with-pytest-0A9EDC?logo=pytest&logoColor=white)

</div>

---

Restaurant owners check three review sites to find out what customers think. RateSpotter puts the latest Reviews from each one on a single page, refreshed live every time the Owner signs in.

> **Try it in one click:** open **[ratespotter.fly.dev](https://ratespotter.fly.dev)** and press **Try the demo**. No sign-up needed. It opens a live dashboard for Boucherie Union Square, a real restaurant in New York.

<p align="center">
  <img src="docs/images/landing.png" alt="RateSpotter landing page with a Try the demo button" width="49%">
  <img src="docs/images/dashboard.png" alt="Dashboard showing live Tripadvisor Reviews for Boucherie Union Square" width="49%">
</p>

## ✨ Features

- **One dashboard, three Platforms:** the latest Google, Yelp and Tripadvisor Reviews side by side, with rating, author and date.
- **Find your restaurant by name and ZIP:** registration searches Google Maps, then links the restaurant's page on each Platform automatically.
- **Secure accounts:** Flask-Login sessions, with passwords stored as salted Werkzeug hashes.
- **Resilient refresh:** if a Platform is down or out of quota, its stored Reviews stay on screen instead of disappearing.
- **One-click demo:** a shared demo account lets visitors try the app without registering.

## 🏗️ How it works

```mermaid
flowchart LR
    Owner([👤 Owner]) -->|HTTPS| App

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

## 🧰 Tech stack

| Layer | Tools |
|---|---|
| Backend | Python, Flask (blueprints), Flask-Login, Werkzeug security, Gunicorn |
| Data | MongoDB Atlas (accounts, plus one Review collection per Owner) |
| Integrations | SerpApi: Google Maps, Yelp and Tripadvisor engines |
| Frontend | Jinja2 templates, CSS |
| Infrastructure | Docker, Fly.io, an interactive Bash deploy wizard |
| Testing | pytest, mongomock, mocked Platform APIs (no keys or quota needed) |

## 📁 Project structure

```text
RateSpotter/
├── main.py, config.py      # app entry point and Flask config
├── routes.py               # pages: register, login, demo, dashboard
├── auth.py                 # MongoDB connection, Flask-Login User
├── ReviewManager.py        # Refresh logic for one Platform
├── scripts/
│   ├── reviews/            # Google, Yelp, Tripadvisor fetchers (SerpApi)
│   ├── utilities/search.py # restaurant search at registration
│   ├── seed_demo.py        # creates the demo account
│   └── deploy_wizard.sh    # guided Atlas + SerpApi + Fly.io setup
├── templates/, static/     # Jinja2 pages and CSS
├── tests/                  # pytest suite with an in-memory MongoDB
└── docs/known-issues.md    # known limitations and possible fixes
```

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

## 🧪 Tests

The tests use an in-memory database and mocked Platforms, so they need no keys and spend no API quota:

```sh
pytest
```

## ☁️ Deploy

```sh
scripts/deploy_wizard.sh
```

The wizard walks through every manual step: MongoDB Atlas (free M0), the SerpApi key, Fly.io secrets and deploy, and seeding the demo. The app runs on one always-on `shared-cpu-1x` 256 MB machine in `iad` (about $2/month). To redeploy after code changes, run `fly deploy`.

## 📜 History

- **2024:** built with Flask and MongoDB, and deployed on Google Cloud Run.
- **December 2026:** revived as a live demo on Fly.io. Tripadvisor had retired its Content API, so all three Platforms moved to SerpApi. The revival also added the one-click demo, a test suite, and a fix so a failed fetch no longer wipes stored Reviews.

Known limitations, each with a possible fix, are listed in [docs/known-issues.md](docs/known-issues.md). Domain terms are defined in [GLOSSARY.md](GLOSSARY.md).

## 🎬 Original 2024 demo

![RateSpotter demo](demo.gif)
