import sys
from unittest import mock

from auth import users_credentials
from scripts import seed_demo


def run(*argv):
    with mock.patch.object(sys, "argv", ["seed_demo", *argv]), \
         mock.patch.object(seed_demo, "get_google_id", return_value="g1") as google, \
         mock.patch.object(seed_demo, "get_yelp_id", return_value="y1"), \
         mock.patch.object(seed_demo, "get_tripadvisor_id", return_value="t1"):
        return seed_demo.main(), google


def test_creates_demo_owner(client):
    users_credentials.delete_many({})
    code, _ = run()
    owner = users_credentials.find_one({"username": "demo"})
    assert code == 0
    assert owner["restaurant_name"] == "Boucherie Union Square"
    assert (owner["google_id"], owner["yelp_id"], owner["tripadvisor_id"]) == ("g1", "y1", "t1")


def test_rerun_is_a_no_op(client):
    code, google = run()  # the client fixture already created a Demo Owner
    assert code == 0
    google.assert_not_called()
    assert users_credentials.count_documents({"username": "demo"}) == 1


def test_replace_and_override_ids(client):
    code, _ = run("--replace", "--google-id", "override")
    assert code == 0
    assert users_credentials.find_one({"username": "demo"})["google_id"] == "override"
    assert users_credentials.count_documents({"username": "demo"}) == 1
