"""Create the Demo Owner: the shared account behind the "Try the demo" button.

Run once, after the database and API keys are set up. On Fly.io:

    fly ssh console -C "python -m scripts.seed_demo"

Locally (with a .env):

    python -m scripts.seed_demo

It looks up the demo Restaurant's Listings the same way registration does
(about 3 API calls). If a lookup picks the wrong Listing, pass the right ID:

    python -m scripts.seed_demo --google-id ChIJ... --yelp-id ... --tripadvisor-id ...

Running it again does nothing if the Demo Owner already exists; pass --replace
to delete and recreate it (and its stored Reviews).
"""
import argparse
import os
import secrets
import sys
import uuid

from werkzeug.security import generate_password_hash

from auth import mongo_client, users_credentials
from scripts.reviews import get_google_id, get_tripadvisor_id, get_yelp_id

DEMO_USERNAME = os.environ.get("DEMO_USERNAME", "demo")
DEMO_RESTAURANT_NAME = "Boucherie Union Square"
DEMO_RESTAURANT_ADDRESS = "225 Park Ave S, New York, NY 10003"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--google-id")
    parser.add_argument("--yelp-id")
    parser.add_argument("--tripadvisor-id")
    parser.add_argument("--replace", action="store_true", help="delete and recreate the Demo Owner")
    args = parser.parse_args()

    if users_credentials.find_one({"username": DEMO_USERNAME}):
        if not args.replace:
            print(f"Demo Owner '{DEMO_USERNAME}' already exists. Nothing to do (use --replace to recreate).")
            return 0
        users_credentials.delete_one({"username": DEMO_USERNAME})
        mongo_client["user_reviews"].drop_collection(f"{DEMO_USERNAME}_review_collection")
        print(f"Deleted existing Demo Owner '{DEMO_USERNAME}' and its stored Reviews.")

    listing_ids = {
        "google_id": args.google_id or get_google_id(DEMO_RESTAURANT_NAME, DEMO_RESTAURANT_ADDRESS),
        "yelp_id": args.yelp_id or get_yelp_id(DEMO_RESTAURANT_NAME, DEMO_RESTAURANT_ADDRESS),
        "tripadvisor_id": args.tripadvisor_id or get_tripadvisor_id(DEMO_RESTAURANT_NAME, DEMO_RESTAURANT_ADDRESS),
    }
    for name, value in listing_ids.items():
        print(f"  {name}: {value or 'NOT FOUND'}")

    if not any(listing_ids.values()):
        print("No Listings found. Check the API keys, then run again.", file=sys.stderr)
        return 1

    users_credentials.insert_one({
        "username": DEMO_USERNAME,
        # Nobody signs in with a password: the demo button signs visitors in directly.
        "password": generate_password_hash(secrets.token_urlsafe(32)),
        "restaurant_id": str(uuid.uuid4()),
        **listing_ids,
        "restaurant_name": DEMO_RESTAURANT_NAME,
        "restaurant_address": DEMO_RESTAURANT_ADDRESS,
    })
    print(f"Created Demo Owner '{DEMO_USERNAME}' for {DEMO_RESTAURANT_NAME}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
