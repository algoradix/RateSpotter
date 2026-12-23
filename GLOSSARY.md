# RateSpotter

A dashboard showing one Restaurant's latest Reviews from several Platforms in one place.

## Language

**Restaurant**:
The real-world business whose Reviews are shown on the dashboard.
_Avoid_: Business, venue, location, account

**Platform**:
A third-party review site: Google, Yelp or Tripadvisor.
_Avoid_: Source, provider, site

**Listing**:
A Restaurant's page on one Platform, identified by that Platform's own ID.
_Avoid_: Place, profile, platform ID

**Review**:
A single customer's rating and comment posted on one Listing.
_Avoid_: Rating, comment, post

**Owner**:
The person who registers a Restaurant and views its dashboard. A Restaurant has exactly one Owner.
_Avoid_: User, account, manager

**Demo Owner**:
The shared Owner of the demo Restaurant, which any visitor can sign in as without registering.
_Avoid_: Guest, test user, demo account

**Refresh**:
Fetching a Restaurant's newest Reviews from every Listing when its Owner opens the dashboard.
_Avoid_: Sync, update, scrape
