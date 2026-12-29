import serpapi
from dotenv import load_dotenv
import os
import uuid
import logging


# Tripadvisor retired its Content API on 2026-08-31, so search Google Maps through SerpApi instead.
load_dotenv()
SERP_API_KEY = os.environ.get("serp_api_k")

def search_restaurants(restaurant_name, restaurant_zip):
    if not SERP_API_KEY:
        logging.error("SerpApi key is not set.")
        return []

    try:
        client = serpapi.Client(api_key=SERP_API_KEY)
        results = client.search({
            "engine": "google_maps",
            "type": "search",
            "google_domain": "google.com",
            "q": f"{restaurant_name} {restaurant_zip}",
            "hl": "en",
            "gl": "us"
        })

        # A single unambiguous match comes back as place_results; otherwise a list in local_results.
        places = results.get('local_results') or ([results['place_results']] if results.get('place_results') else [])

        return [
            {
                'id': str(uuid.uuid4()),
                'name': place.get('title', 'Unknown'),
                'address': place.get('address', 'Unknown')
            }
            for place in places
        ]

    except Exception as e:
        logging.error(f"An unexpected error occurred while searching for restaurants: {e}")

    return []
