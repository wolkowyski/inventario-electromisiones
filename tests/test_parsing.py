import pytest
from conftest import BASE, core, response


def test_categories_are_discovered_from_the_menu(store):
    cats = core.descubrir_categorias()
    assert set(cats) == {"2", "3", "4"}  # "/contacto" and other domains are ignored


def test_json_listing_follows_pagination(store):
    found = core.escanear_categoria(f"{BASE}/3-materiales")
    assert set(found) == {"1", "2", "3"}
    assert found["1"] == {
        "url": f"{BASE}/cables/1-cable-unipolar.html",
        "nombre": "Cable unipolar 2,5 mm",
        "codigo": "CAB-25",
    }
    assert found["3"]["codigo"] == ""


def test_html_listing_is_the_fallback(store):
    found = core.escanear_categoria(f"{BASE}/4-tomas")
    assert found == {"4": {"url": f"{BASE}/tomas/4-toma-doble.html", "nombre": "", "codigo": ""}}


def test_max_pages_limits_the_scan(store):
    assert set(core.escanear_categoria(f"{BASE}/3-materiales", max_paginas=1)) == {"1", "2"}


def test_nested_sitemaps_are_followed(store):
    assert core.urls_desde_sitemap() == {"5": f"{BASE}/extra/5-producto-solo-en-sitemap.html"}


@pytest.mark.parametrize(
    ("html", "codigo", "nombre"),
    [
        ('<div data-product=\'{"reference": "A-1", "name": "Desde JSON"}\'></div>', "A-1", "Desde JSON"),
        ('<h1>Desde span</h1><div class="product-reference"><span>B-2</span></div>', "B-2", "Desde span"),
        ('<h1>Desde itemprop</h1><meta itemprop="sku" content="C-3">', "C-3", "Desde itemprop"),
        (
            '<h1>Desde ld+json</h1><script type="application/ld+json">{"@type": "Product", "sku": "D-4"}</script>',
            "D-4",
            "Desde ld+json",
        ),
        ("<h1>Desde texto</h1><p>Referencia: E-5/2</p>", "E-5/2", "Desde texto"),
        ("<h1>Sin referencia</h1>", "", "Sin referencia"),
    ],
)
def test_product_page_reference_strategies(store, html, codigo, nombre):
    store.fichas["/x/9-producto.html"] = html
    assert core.extraer_ficha(f"{BASE}/x/9-producto.html") == {"nombre": nombre, "codigo": codigo}


def test_missing_product_page_returns_none(store):
    assert core.extraer_ficha(f"{BASE}/no/existe-99.html") is None


def test_network_errors_are_recorded_not_raised(store):
    store.down = True
    assert core.get(f"{BASE}/") is None
    assert core.ERRORES == [f"ConnectionError: {BASE}/"]


def test_throttling_is_recorded(store, monkeypatch):
    monkeypatch.setattr(store, "get", lambda url, **kw: response("slow down", status=429))
    monkeypatch.setattr(core.SESION, "get", store.get)
    core.get(f"{BASE}/")
    assert core.ERRORES == [f"HTTP 429: {BASE}/"]


def test_session_respects_retry_after():
    core.configurar_sesion(2)
    retry = core.SESION.get_adapter("https://tienda.test").max_retries
    assert retry.respect_retry_after_header is True
    assert 429 in retry.status_forcelist


def test_configurar_sitio_changes_base_and_domain(monkeypatch):
    monkeypatch.setattr(core, "BASE", core.BASE)
    monkeypatch.setattr(core, "DOMINIO", core.DOMINIO)
    core.configurar_sitio("https://www.otra-tienda.com.ar/")
    assert core.BASE == "https://www.otra-tienda.com.ar"
    assert core.es_del_sitio("https://otra-tienda.com.ar/1-x.html")
    assert not core.es_del_sitio("https://www.electromisiones.com.ar/1-x.html")


def test_merge_keeps_known_data():
    prods = {"1": {"url": "u", "nombre": "Nombre viejo", "codigo": ""}}
    core.fusionar(prods, {"1": {"url": "u", "nombre": "Otro", "codigo": "X-1"}, "2": {"url": "v", "nombre": "N"}})
    assert prods["1"] == {"url": "u", "nombre": "Nombre viejo", "codigo": "X-1"}
    assert prods["2"]["nombre"] == "N"
