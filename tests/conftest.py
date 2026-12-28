"""Smoke-test setup: in-memory MongoDB (mongomock) and no real API calls."""
import os
import sys
from pathlib import Path
from unittest import mock

import mongomock
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.update({
    "mongo_user": "test",
    "mongo_pw": "test",
    "mongo_host": "example.invalid",
    "auth_db": "auth_db",
    "user_credentials": "user_credentials",
    "FLASK_SECRET_KEY": "test-secret",
    "DEMO_USERNAME": "demo",
})

# auth.py connects at import time, so swap the client class before anything imports it.
mock.patch("pymongo.mongo_client.MongoClient", lambda *args, **kwargs: mongomock.MongoClient()).start()

import config  # noqa: E402
import routes  # noqa: E402
from auth import mongo_client, users_credentials  # noqa: E402

PLATFORMS = ("google", "yelp", "tripadvisor")


def make_reviews(platform, newest_date="2026-12-01"):
    return [
        {"platform_name": platform, "review_id": f"{platform}-{i}", "post_date": newest_date if i == 0 else f"2026-11-0{i}",
         "user": f"{platform} reviewer {i}", "avatar": "", "rating": 5, "title": "N/A", "text": f"{platform} text {i}"}
        for i in range(3)
    ]


@pytest.fixture
def fetchers():
    """Patch the three Platform fetchers; each returns fresh sample Reviews and counts calls."""
    patches = {
        p: mock.patch(f"ReviewManager.get_and_format_{p}_reviews_from_api", side_effect=lambda p=p: make_reviews(p))
        for p in PLATFORMS
    }
    mocks = {p: patch.start() for p, patch in patches.items()}
    yield mocks
    for patch in patches.values():
        patch.stop()


@pytest.fixture
def client():
    config.app.config.update(TESTING=True)
    routes.cache.clear()
    for name in mongo_client.list_database_names():
        mongo_client.drop_database(name)
    users_credentials.insert_one({
        "username": "demo", "password": "!unusable", "restaurant_id": "x",
        "tripadvisor_id": "1", "yelp_id": "2", "google_id": "3",
        "restaurant_name": "Boucherie Union Square", "restaurant_address": "225 Park Ave S, New York, NY 10003",
    })
    with config.app.test_client() as c:
        yield c
