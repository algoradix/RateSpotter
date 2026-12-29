import serpapi
from dotenv import load_dotenv
import os
import uuid
from flask_login import current_user
import logging

from auth import users_credentials
from settings import reviews_to_store


# Tripadvisor retired its Content API on 2026-08-31, so Tripadvisor goes through SerpApi like Google and Yelp.
load_dotenv()
SERP_API_KEY = os.environ.get("serp_api_k")

def get_tripadvisor_id(restaurant_name, restaurant_address):
    if not SERP_API_KEY:
        logging.error("SerpApi key is not set.")
        return None

    try:
        client = serpapi.Client(api_key=SERP_API_KEY)
        results = client.search({
            "engine": "tripadvisor",
            "q": f"{restaurant_name} {restaurant_address}",
            "ssrc": "r",  # restaurants only
        })

        if 'places' not in results or not results['places']:
            logging.error(f"No Tripadvisor results found for {restaurant_name} at {restaurant_address}")
            return None

        tripadvisor_id = results['places'][0].get('place_id')
        if not tripadvisor_id:
            logging.error(f"Tripadvisor ID not found for {restaurant_name} at {restaurant_address}")
            return None

        return tripadvisor_id

    except Exception as e:
        logging.error(f"An unexpected error occurred while getting Tripadvisor ID: {e}")

    return None

def get_and_format_tripadvisor_reviews_from_api():
    if not SERP_API_KEY:
        logging.error("SerpApi key is not set.")
        return []

    try:
        user = users_credentials.find_one({'username': current_user.username})
        if not user:
            logging.error(f"User not found: {current_user.username}")
            return []

        tripadvisor_id = user.get('tripadvisor_id')
        if not tripadvisor_id:
            logging.error(f"Tripadvisor ID not found for user: {current_user.username}")
            return []

        client = serpapi.Client(api_key=SERP_API_KEY)
        results = client.search({
            "engine": "tripadvisor_reviews",
            "place_id": tripadvisor_id,
            "sort_by": "most_recent",
            "limit": reviews_to_store,
        })

        return format_tripadvisor(results)
    except Exception as e:
        logging.error(f"An unexpected error occurred while getting and formatting Tripadvisor reviews from API: {e}")
        return []


def format_tripadvisor(api_reviews):
    reviews = []

    try:
        for review in api_reviews.get("reviews", [])[:reviews_to_store]:
            author = review.get('author', {})

            reviews.append({
                'platform_name': 'tripadvisor',
                "review_id": str(uuid.uuid4()),
                "post_date": review.get('date', 0),
                "user": author.get('display_name') or author.get('username', 'None'),
                "avatar": author.get('avatar', ''),
                "rating": review.get('rating', 0),
                "title": "N/A",
                "text": review.get('snippet', 'None')
            })
        if len(reviews) < reviews_to_store:
            logging.error(f"Not enough reviews in the Tripadvisor response. Requested: {reviews_to_store}, Available: {len(reviews)}")
        return reviews

    except Exception as e:
        logging.error(f"An unexpected error occurred while formatting Tripadvisor reviews: {e}")
        return []
