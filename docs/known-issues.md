# Known issues

RateSpotter was revived in December 2026 to run as a live portfolio demo, changing the 2024 code as little as possible. Only the problems that stopped it working were fixed (see [Fixed in the revival](#fixed-in-the-revival)). Everything below is known and deliberately left as is. Terms follow [GLOSSARY.md](../GLOSSARY.md).

Each entry gives the problem, its effect, and a possible fix.

## Reviews and Refresh

### No scheduled Refresh
- **Problem:** Reviews are only fetched when an Owner opens the dashboard; there is no background job.
- **Effect:** The first dashboard load after sign-in waits on three external APIs, and a Restaurant nobody visits is never updated.
- **Possible fix:** Move fetching into a scheduled job (e.g. a Fly.io scheduled machine) and make the dashboard read only from the database.

### Fetchers are tied to the web request
- **Problem:** The Platform fetchers in `scripts/reviews/` read `flask_login.current_user` to find the Listing IDs.
- **Effect:** They only work inside a signed-in request, which blocks a scheduled Refresh and makes them awkward to test.
- **Possible fix:** Pass the Listing ID in as an argument.

### The review cache lives in process memory
- **Problem:** `routes.py` keeps a module-level `cache` dict of `ReviewManager`s per Owner.
- **Effect:** It is lost on every restart or deploy, isn't shared between processes (so gunicorn must stay at one worker), and grows with every Owner who signs in until they log out.
- **Possible fix:** Drop the cache once the dashboard reads straight from the database.

### Delete-and-rewrite storage
- **Problem:** When the newest fetched Review differs from the newest stored one, all of that Platform's stored Reviews are deleted and the fetched ones inserted.
- **Effect:** History is never kept; only the latest 3 Reviews per Platform exist.
- **Possible fix:** Upsert Reviews by a stable ID and keep history.

### Random Review IDs
- **Problem:** Each fetched Review gets a fresh `uuid4` instead of the Platform's own ID.
- **Effect:** The same Review can't be recognised across fetches, so deduplication is impossible.
- **Possible fix:** Use the Platform's review ID.

### Comparing only the newest date
- **Problem:** A Refresh decides whether anything changed by comparing just the newest Review's date.
- **Effect:** Edits to older Reviews, or a deleted newest Review, can be missed or cause needless rewrites.
- **Possible fix:** Compare by Review ID (needs the previous fix).

### A failed delete crashes the dashboard
- **Problem:** The template loops over `review_count` and indexes a cursor limited to 3 results.
- **Effect:** If a delete ever fails and more than 3 Reviews are stored, the dashboard throws and the Owner is logged out.
- **Possible fix:** Loop over the returned Reviews instead of indexing by count.

### Placeholder Refresh button and time
- **Problem:** The dashboard's "Refresh" button does nothing, and "Last Refreshed: 1:45:20" is hardcoded.
- **Effect:** Misleading UI.
- **Possible fix:** Wire the button to a Refresh and store the real time, or remove both.

## Registration

### Restaurant search uses the retired Tripadvisor API
- **Problem:** Tripadvisor retired its Content API on 2026-08-31. The "find your restaurant" step of registration (`scripts/utilities/search.py`) still calls it, and every call now fails with HTTP 403.
- **Effect:** New Owners can't register: every search says "No matching restaurants found." The demo is unaffected. The deploy wizard still asks for the dead `tripadv_api_k`.
- **Possible fix:** Search through SerpApi instead (its Tripadvisor search gives only a city, not a street address, so Google Maps search may fit better), then drop `tripadv_api_k`.

## API quotas and cost

### SerpApi free tier is small
- **Problem:** Reviews from all three Platforms come through SerpApi, whose free plan allows 250 searches per month.
- **Effect:** Each first dashboard load after a sign-in or restart costs 3 SerpApi searches. When the quota runs out, every Platform shows their last stored Reviews (they are no longer wiped, see below) until the quota resets.
- **Possible fix:** A scheduled Refresh at a fixed rate, or a paid plan.

### Registration costs about 6 API calls
- **Problem:** Registering looks up three Listings (3 SerpApi searches), and the first dashboard load fetches from all three Platforms.
- **Effect:** Open registration on a public site can drain the free quotas.
- **Possible fix:** Rate-limit registration (`Flask-Limiter` is already in `requirements.txt` but unused), or require an invite.

### One visitor's demo logout clears the cache for everyone
- **Problem:** Every visitor shares the Demo Owner, and logging out deletes that Owner's cache entry.
- **Effect:** The next demo visitor triggers a fresh Refresh (3 SerpApi searches).
- **Possible fix:** Don't clear the Demo Owner's cache on logout, or fix the cache issue above.

## Demo

### The real restaurant can't register
- **Problem:** Registration rejects a Restaurant already linked to an Owner, and the Demo Owner holds Boucherie Union Square.
- **Effect:** Someone who actually runs Boucherie Union Square gets "Restaurant is already linked to another account."
- **Possible fix:** Acceptable for a portfolio deployment. Link Restaurants by Listing ID instead of name if it matters.

### One Owner per Restaurant, matched by name
- **Problem:** The "already linked" check compares Restaurant names, not Listings.
- **Effect:** Two different restaurants with the same name can't both register; two managers of one restaurant can't share it.
- **Possible fix:** Match on Listing ID, and allow several Owners per Restaurant if needed.

## Security

### Database accepts any IP
- **Problem:** Fly.io machines have no fixed outgoing IP, so the Atlas allowlist is `0.0.0.0/0`.
- **Effect:** The database password is the only protection.
- **Possible fix:** A Fly static egress IP (paid), then allowlist just that address.

### No CSRF protection
- **Problem:** Forms post without CSRF tokens (`Flask-WTF` is installed but unused).
- **Effect:** Another site could submit forms on a signed-in Owner's behalf.
- **Possible fix:** Enable `flask_wtf.CSRFProtect` and add tokens to the forms.

### No password rules or login rate limit
- **Problem:** Any password is accepted, and login attempts are unlimited.
- **Effect:** Weak passwords and brute-force attempts.
- **Possible fix:** Minimum length, plus `Flask-Limiter` on `/login`.

### Session secret falls back to a random value
- **Problem:** If `FLASK_SECRET_KEY` isn't set, a random one is generated at startup.
- **Effect:** Every restart signs everyone out. (The deploy wizard sets it.)
- **Possible fix:** Fail at startup when it's missing.

## Maintenance

### Outdated, pinned dependencies
- **Problem:** `requirements.txt` pins mid-2024 versions, including `requests==2.32.1`, which was yanked from PyPI over CVE-2024-35195.
- **Effect:** Missed security and bug fixes. (That CVE concerns `verify=False`, which this app doesn't use.)
- **Possible fix:** Upgrade and re-run the tests.

### Unused dependencies
- **Problem:** `Flask-Caching`, `Flask-Limiter`, `Flask-PyMongo`, `Flask-WTF` are installed but never imported, and `pathlib` is an obsolete PyPI backport of a standard-library module.
- **Effect:** A bigger image and more to keep patched.
- **Possible fix:** Remove them, or use them for the fixes above.

### Debug `print` and catch-all error handling
- **Problem:** `ReviewManager` prints "object created …", and most functions catch every exception, log it and continue.
- **Effect:** Real failures are hidden behind generic "please try again" messages.
- **Possible fix:** Use `logging`, and catch only expected errors.

### Mixed naming
- **Problem:** The code says "user", "platform ID" and "update" where the glossary says Owner, Listing and Refresh.
- **Effect:** The code and the domain language don't match.
- **Possible fix:** Rename as code is touched.

## Fixed in the revival

- **Fetch once per Refresh:** each Platform was fetched two or three times per dashboard load. It's now fetched once.
- **A failed fetch no longer wipes Reviews:** an empty fetch (quota used up, network error) used to delete the stored Reviews and write nothing. Now the stored Reviews are kept.
- **Secrets kept out of the image:** `.env` was copied into the Docker image. It's now in `.dockerignore`.
- **Configurable database host:** the Atlas host was hardcoded. It's now the `mongo_host` env var, and the credentials are URL-escaped.
- **Tripadvisor Reviews through SerpApi:** Tripadvisor retired its Content API on 2026-08-31, so Tripadvisor Reviews and Listing lookups now use SerpApi's Tripadvisor engines. The fetcher always returns a list.
- **Previously broken:** the old Cloud Run deployment returned HTTP 500. The app now deploys to Fly.io (see the README).
