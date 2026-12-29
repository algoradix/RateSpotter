from scripts.reviews.tripadvisor import format_tripadvisor


def serpapi_review(i):
    """Shape of one review in SerpApi's tripadvisor_reviews response."""
    return {"title": f"Title {i}", "snippet": f"Text {i}", "rating": 5 - i, "review_id": str(i), "date": f"2026-12-2{i}",
            "author": {"username": f"user{i}", "display_name": f"Name {i}", "avatar": f"https://a/{i}.jpg"}}


def test_formats_newest_reviews():
    reviews = format_tripadvisor({"reviews": [serpapi_review(i) for i in range(5)]})
    assert len(reviews) == 3
    assert reviews[0] | {"review_id": None} == {
        "platform_name": "tripadvisor", "review_id": None, "post_date": "2026-12-20", "user": "Name 0",
        "avatar": "https://a/0.jpg", "rating": 5, "title": "N/A", "text": "Text 0"}


def test_fewer_or_no_reviews():
    assert len(format_tripadvisor({"reviews": [serpapi_review(0)]})) == 1
    assert format_tripadvisor({"error": "quota"}) == []
