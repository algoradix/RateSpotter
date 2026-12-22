from auth import mongo_client
from tests.conftest import make_reviews


def stored(platform):
    return list(mongo_client["user_reviews"]["demo_review_collection"].find({"platform_name": platform}))


def test_public_pages_render(client):
    for path in ("/", "/login", "/find_restaurant"):
        assert client.get(path).status_code == 200, path


def test_demo_button_is_offered(client):
    assert b"Try the demo" in client.get("/").data
    assert b"Try the demo" in client.get("/login").data


def test_dashboard_requires_login(client):
    response = client.get("/user_homepage")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_demo_signs_in_and_shows_banner(client, fetchers):
    response = client.post("/demo", follow_redirects=True)
    assert response.status_code == 200
    assert b"Demo account: live Reviews for Boucherie Union Square from Google, Yelp and Tripadvisor." in response.data
    assert b"google reviewer 0" in response.data


def test_refresh_fetches_each_platform_once(client, fetchers):
    client.post("/demo", follow_redirects=True)
    for platform, fetcher in fetchers.items():
        assert fetcher.call_count == 1, platform
        assert len(stored(platform)) == 3


def test_second_visit_uses_cache(client, fetchers):
    client.post("/demo", follow_redirects=True)
    client.get("/user_homepage")
    for fetcher in fetchers.values():
        assert fetcher.call_count == 1


def test_failed_fetch_keeps_stored_reviews(client, fetchers):
    client.post("/demo", follow_redirects=True)
    client.get("/logout")

    fetchers["google"].side_effect = lambda: []  # e.g. SerpApi quota exhausted
    response = client.post("/demo", follow_redirects=True)

    assert len(stored("google")) == 3
    assert b"google reviewer 0" in response.data


def test_newer_reviews_replace_stored_ones(client, fetchers):
    client.post("/demo", follow_redirects=True)
    client.get("/logout")

    fetchers["yelp"].side_effect = lambda: make_reviews("yelp", newest_date="2026-12-20")
    client.post("/demo", follow_redirects=True)

    dates = sorted(r["post_date"] for r in stored("yelp"))
    assert len(dates) == 3 and dates[-1] == "2026-12-20"


def test_www_redirects_to_canonical_host(client, monkeypatch):
    import config
    monkeypatch.setattr(config, "canonical_host", "ratespotter.click")
    response = client.get("/login?x=1", base_url="https://www.ratespotter.click")
    assert response.status_code == 301
    assert response.headers["Location"] == "https://ratespotter.click/login?x=1"
    assert client.get("/login", base_url="https://ratespotter.fly.dev").status_code == 200
