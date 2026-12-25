import threading
import time

import pytest

from inventario import store as store_module
from inventario.store import Cancelled, Store, StoreDown, normalize_url


def test_listing_brings_products_and_pages(store):
    client = Store(store.url)
    products, pages = client.listing(f"{store.url}/3-cables")
    assert (len(products), pages) == (36, 2)
    assert products["11"] == {
        "url": f"{store.url}/articulos/11-cable_unipolar_1_mm2.html",
        "nombre": "Cable unipolar 1 mm²",
        "codigo": "CAB-1",
    }
    assert store.requests == ["/3-cables?resultsPerPage=36"]  # one request: asking for page=1 costs a redirect


def test_a_missing_page_is_not_an_error(store):
    client = Store(store.url)
    assert client.listing(f"{store.url}/99-no_existe") == ({}, 0)
    assert client.product_page(f"{store.url}/x/99-no.html") == {"nombre": "", "codigo": ""}
    assert client.errors == []


@pytest.mark.parametrize("status", [429, 500, 503])
def test_a_temporary_failure_is_retried(store, status):
    answers = [(status, {}), (status, {}), None]
    store.fault = lambda path, page: answers.pop(0)
    client = Store(store.url)
    assert client.categories()
    assert client.errors == []


def test_a_rejection_is_recorded_and_not_insisted_on(store):
    store.fault = lambda path, page: (403, {})
    client = Store(store.url)
    assert client.categories() is None
    assert client.errors == [f"HTTP 403: {store.url}"]
    assert len(store.requests) == 1


def test_retry_after_slows_everything_down_and_can_be_cancelled(store):
    pauses, stop = [], threading.Event()
    store.fault = lambda path, page: (429, {"Retry-After": "3600"})
    client = Store(store.url, stop=stop, on_pause=pauses.append)
    threading.Timer(0.3, stop.set).start()
    started = time.monotonic()
    with pytest.raises(Cancelled):
        client.categories()
    assert time.monotonic() - started < 2
    assert pauses == [store_module.MAX_WAIT]  # an hour would look like a frozen program


def test_it_gives_up_when_the_store_goes_down(store):
    store.fault = lambda path, page: (0, {})  # hangs up
    client = Store(store.url)
    with pytest.raises(StoreDown, match="ConnectionError"):
        for _ in range(store_module.FAILURES_TO_GIVE_UP):
            client.get(client.url)


@pytest.mark.parametrize(
    ("typed", "url"),
    [
        (" www.tienda.com.ar/ ", "https://www.tienda.com.ar"),
        ("http://127.0.0.1:8100", "http://127.0.0.1:8100"),
        ("tienda", None),
        ("ftp://tienda.com", None),
        ("", None),
    ],
)
def test_normalize_url(typed, url):
    assert normalize_url(typed) == url
