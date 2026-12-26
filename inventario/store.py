"""Talks to the store: several requests at a time, with retries, pauses and a limit to how much it insists."""

import threading
import time
from urllib.parse import urlparse

from inventario import parsing

DEFAULT_URL = "https://www.electromisiones.com.ar"
PER_PAGE = 36
TIMEOUT = (8, 25)
MAX_WAIT = 120  # a longer Retry-After would look like a frozen program
FAILURES_TO_GIVE_UP = 10  # in a row
BACKOFF = 1.0  # seconds before the first retry; it doubles each time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/128.0.0.0 Safari/537.36",
    "Accept-Language": "es-AR,es;q=0.9",
}
# With these headers PrestaShop answers a listing as data instead of as a web page
JSON_HEADERS = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
}


class Cancelled(Exception):
    pass


class StoreDown(Exception):
    """Too many requests in a row without an answer: insisting would only lose time."""


def normalize_url(url):
    """The address of the store as the program uses it, or None if it is not one."""
    url = (url or "").strip()
    if url and "://" not in url:
        url = "https://" + url
    p = urlparse(url)
    if p.scheme not in ("http", "https") or "." not in p.netloc:
        return None
    return f"{p.scheme}://{p.netloc}{p.path.rstrip('/')}"


class Store:
    def __init__(self, url=DEFAULT_URL, workers=8, stop=None, on_pause=None):
        # Loaded when it is needed, like the other big libraries: without them the window opens sooner
        import requests
        from requests.adapters import HTTPAdapter

        self.url = url
        self.stop = stop or threading.Event()
        self.on_pause = on_pause or (lambda seconds: None)
        self.errors = []  # one line for each page that could not be read
        self._failures = 0  # in a row
        self._resume_at = 0.0
        self._no_answer = requests.RequestException
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        adapter = HTTPAdapter(pool_connections=workers, pool_maxsize=workers)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def get(self, url, **kwargs):
        """The answer, or None if the store never gave a useful one. In that case it is noted in `errors`."""
        attempt = 0
        while True:
            self._wait(self._resume_at - time.monotonic())
            attempt += 1
            pause = BACKOFF * 2 ** (attempt - 1)
            try:
                r = self.session.get(url, timeout=TIMEOUT, **kwargs)
            except self._no_answer as e:
                problem, attempts = type(e).__name__, 4
            else:
                if r.status_code < 500 and r.status_code not in (403, 429):
                    self._failures = 0
                    return r
                problem, attempts = f"HTTP {r.status_code}", {403: 1, 429: 8}.get(r.status_code, 4)
                if r.status_code == 429:
                    asked = r.headers.get("Retry-After", "")
                    pause = min(float(asked) if asked.isdigit() else pause, MAX_WAIT)
                    if time.monotonic() + pause > self._resume_at + 1:
                        self.on_pause(pause)
                    # The whole program slows down, not only the request that was rejected
                    self._resume_at = max(self._resume_at, time.monotonic() + pause)
            if attempt >= attempts:
                self.errors.append(f"{problem}: {url}")
                self._failures += 1
                if self._failures >= FAILURES_TO_GIVE_UP:
                    raise StoreDown(problem)
                return None
            self._wait(pause)

    def _wait(self, seconds):
        if self.stop.wait(max(0.0, seconds)):
            raise Cancelled

    def _read(self, url, parse, missing, **kwargs):
        r = self.get(url, **kwargs)
        if r is None:
            return None
        if r.status_code != 200:
            return missing
        try:
            return parse(r)
        except Exception as e:  # one odd page cannot stop the other thousands
            self.errors.append(f"{type(e).__name__}: {url}")
            return None

    # Each of these returns None when the store did not answer, which is not the same as having nothing

    def categories(self):
        return self._read(self.url, lambda r: parsing.categories(r.text, self.url), {})

    def listing(self, url, page=1):
        """Products of a page of a category and how many pages it has (0 if the store does not say)."""

        def parse(r):
            if "json" in r.headers.get("Content-Type", "").lower():
                return parsing.listing_from_json(r.json(), self.url)
            return parsing.listing_from_html(r.text, self.url)

        # The first page goes without a number: with it, PrestaShop answers a redirect and costs a second request
        params = {"page": page, "resultsPerPage": PER_PAGE} if page > 1 else {"resultsPerPage": PER_PAGE}
        return self._read(url, parse, ({}, 0), params=params, headers=JSON_HEADERS)

    def product_page(self, url):
        return self._read(url, lambda r: parsing.product_page(r.text), {"nombre": "", "codigo": ""})

    def sitemap(self):
        """Every product of the sitemaps, as {id: address}."""
        found, seen = {}, set()
        pending = [f"{self.url}/1_index_sitemap.xml", f"{self.url}/sitemap.xml"]
        while pending:
            url = pending.pop()
            if url in seen:
                continue
            seen.add(url)
            nested, products = self._read(url, lambda r: parsing.sitemap(r.text, self.url), ([], {})) or ([], {})
            pending += nested
            found.update(products)
        return found
