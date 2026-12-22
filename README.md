# RateSpotter

RateSpotter is a full-stack web app that gives a restaurant's Owner a snapshot of its latest Reviews from three Platforms (Google, Yelp and Tripadvisor) in one place.

It uses Flask as the web framework, MongoDB Atlas and Flask-Login for the database and authentication, and Docker for containerization, deployed on Fly.io.

**Live:** https://ratespotter.click — click **Try the demo** to sign in without registering (live Reviews for Boucherie Union Square).
Fallback: https://ratespotter.fly.dev

Built in 2024 and revived in December 2026 with minimal changes. See [docs/known-issues.md](docs/known-issues.md) for what's deliberately left as is, and [GLOSSARY.md](GLOSSARY.md) for the domain terms.

## Local development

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
   tripadv_api_k=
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

4. Create the demo account (once per database; about 3 API calls):
   ```sh
   python -m scripts.seed_demo
   ```

## Tests

Smoke tests use an in-memory database and mocked Platforms, so they need no keys and spend no API quota:

```sh
pytest
```

## Deploy

```sh
scripts/deploy_wizard.sh
```

The wizard walks through every manual step: MongoDB Atlas (free M0), the SerpApi and Tripadvisor keys, Fly.io secrets and deploy, seeding the demo, the Porkbun domain and DNS, and removing the old Cloud Run service. It runs one always-on `shared-cpu-1x` 256 MB machine in `iad` (about $2/month).

To redeploy after code changes: `fly deploy`.

## Demo

![RateSpotter demo](https://github.com/algoradix/RateSpotter/blob/main/demo.gif)
