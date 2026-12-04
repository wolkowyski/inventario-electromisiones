"""A fake PrestaShop store served from memory, so the tests never touch the network."""

import json
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import inventario_electromisiones as core  # noqa: E402

BASE = "https://tienda.test"


def response(body, status=200, content_type="text/html; charset=utf-8"):
    r = requests.Response()
    r.status_code = status
    r._content = body.encode("utf-8") if isinstance(body, str) else body
    r.headers["Content-Type"] = content_type
    r.encoding = "utf-8"
    return r


def listing(products, pages_count):
    return json.dumps({"products": products, "pagination": {"pages_count": pages_count}})


class FakeStore:
    """Maps (path, page) to a response. Tests edit `products` and `fichas` to simulate changes."""

    def __init__(self):
        self.down = False
        self.requests = []
        # Category 3 answers JSON over two pages; category 4 only has HTML (fallback path)
        self.products = {
            "3": [
                [
                    {
                        "id_product": 1,
                        "url": f"{BASE}/cables/1-cable-unipolar.html",
                        "name": "Cable unipolar 2,5 mm",
                        "reference": "CAB-25",
                    },
                    {
                        "id_product": 2,
                        "url": f"{BASE}/llaves/2-llave-termica.html",
                        "name": "Llave térmica 2x16 A",
                        "reference": "LT-216",
                    },
                ],
                [
                    {
                        "id_product": 3,
                        "url": f"{BASE}/lamparas/3-lampara-led.html",
                        "name": "Lámpara LED 9 W",
                        "reference": "",
                    },
                ],
            ],
        }
        self.html_category = (
            f'<a href="{BASE}/tomas/4-toma-doble.html">Toma</a><a href="https://otro.test/9-x.html">x</a>'
        )
        self.fichas = {
            "/lamparas/3-lampara-led.html": (
                '<div id="product-details" data-product=\'{"reference": "LED-9", "name": "Lámpara LED 9 W"}\'></div>'
            ),
            "/tomas/4-toma-doble.html": '<h1>Toma doble</h1><span itemprop="sku" content="TD-1"></span>',
            "/extra/5-producto-solo-en-sitemap.html": "<h1>Solo en sitemap</h1><p>Referencia: SM-5</p>",
        }

    def get(self, url, params=None, headers=None, timeout=None, **kw):
        self.requests.append(url)
        if self.down:
            raise requests.ConnectionError("store is down")
        path = url.replace(BASE, "") or "/"
        page = (params or {}).get("page", 1)

        if path == "/":
            links = "".join(f'<a href="{BASE}{p}">c</a>' for p in ("/3-materiales", "/4-tomas", "/contacto"))
            return response(f"<html><body>{links}<a href='https://otro.test/5-ajena'>x</a></body></html>")
        if path == "/2-inicio":
            return response(listing([], 1), content_type="application/json")
        if path == "/3-materiales":
            pages = self.products["3"]
            items = pages[page - 1] if page <= len(pages) else []
            return response(listing(items, len(pages)), content_type="application/json")
        if path == "/4-tomas":
            return response(self.html_category if page == 1 else "<html></html>")
        if path == "/1_index_sitemap.xml":
            return response(
                f"<sitemapindex><sitemap><loc>{BASE}/1_es_0_sitemap.xml</loc></sitemap></sitemapindex>",
                content_type="application/xml",
            )
        if path == "/1_es_0_sitemap.xml":
            return response(
                f"<urlset><url><loc>{BASE}/extra/5-producto-solo-en-sitemap.html</loc></url></urlset>",
                content_type="application/xml",
            )
        if path in self.fichas:
            return response(self.fichas[path])
        return response("not found", status=404)


@pytest.fixture()
def store(monkeypatch):
    fake = FakeStore()
    monkeypatch.setattr(core, "BASE", core.BASE)
    monkeypatch.setattr(core, "DOMINIO", core.DOMINIO)
    core.configurar_sitio(BASE)
    monkeypatch.setattr(core.SESION, "get", fake.get)
    core.ERRORES.clear()
    return fake


class Events(list):
    """Collects the events the engine reports (the GUI uses a queue.Queue)."""

    def put(self, ev):
        self.append(ev)

    def of(self, kind):
        return [e for e in self if e[0] == kind]
