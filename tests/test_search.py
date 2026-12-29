from unittest import mock

from scripts.utilities import search


def run_search(response):
    with mock.patch.object(search, "SERP_API_KEY", "k"), mock.patch.object(search.serpapi, "Client") as client:
        client.return_value.search.return_value = response
        return search.search_restaurants("Boucherie", "10003")


def test_single_match():
    found = run_search({"place_results": {"title": "Boucherie Union Square", "address": "225 Park Ave S, New York, NY 10003"}})
    assert [(r["name"], r["address"]) for r in found] == [("Boucherie Union Square", "225 Park Ave S, New York, NY 10003")]


def test_several_matches():
    found = run_search({"local_results": [{"title": "A", "address": "1 St"}, {"title": "B", "address": "2 St"}]})
    assert [r["name"] for r in found] == ["A", "B"]


def test_no_match():
    assert run_search({"search_information": {}}) == []
