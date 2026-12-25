import pytest

from inventario import parsing

BASE = "https://tienda.test"


def test_categories_come_from_the_menu():
    html = "".join(
        f'<a href="{u}">x</a>'
        for u in (
            f"{BASE}/3-cables?order=1#top",
            "/4-luces",
            "/contacto",
            "/content/5-envios",
            "https://otra.test/6-ajena",
        )
    )
    assert parsing.categories(html, BASE) == {
        "2": f"{BASE}/2-inicio",
        "3": f"{BASE}/3-cables",
        "4": f"{BASE}/4-luces",
    }


def test_sitemap_reads_plain_and_cdata_addresses():
    # The official PrestaShop module writes CDATA when the friendly URLs are on
    xml = f"""<urlset><url><loc><![CDATA[{BASE}/a/5-uno.html]]></loc></url><url><loc> {BASE}/a/6-dos.html </loc></url>
    <url><loc>https://otra.test/7-tres.html</loc></url><sitemap><loc>{BASE}/1_es_0_sitemap.xml</loc></sitemap></urlset>"""
    assert parsing.sitemap(xml, BASE) == (
        [f"{BASE}/1_es_0_sitemap.xml"],
        {"5": f"{BASE}/a/5-uno.html", "6": f"{BASE}/a/6-dos.html"},
    )


@pytest.mark.parametrize(
    ("html", "code", "name"),
    [
        (
            '<div id="product-details" data-product="{&quot;reference&quot;:&quot;A-1&quot;,'
            '&quot;name&quot;:&quot;Toma 5&quot;}">',
            "A-1",
            "Toma 5",
        ),
        ('<div data-product=\'{"reference": "A-1", "name": "Desde JSON"}\'></div>', "A-1", "Desde JSON"),
        ('<h1>Desde span</h1><div class="product-reference"><span>B-2</span></div>', "B-2", "Desde span"),
        ('<h1>Desde itemprop</h1><meta itemprop="sku" content="C-3">', "C-3", "Desde itemprop"),
        ('<h1>Desde ld</h1><script type="application/ld+json">[{"sku": "D-4"}]</script>', "D-4", "Desde ld"),
        ("<h1>Desde texto</h1><p>Referencia: E-5/2</p>", "E-5/2", "Desde texto"),
        ("<h1>Desde texto</h1><p>REF. 79449 $ 100</p>", "79449", "Desde texto"),
        ("<h1>REFLECTOR LED 50 W</h1><p>Referencias de clientes</p>", "", "REFLECTOR LED 50 W"),
        ('<h1>Dato raro</h1><div data-product="5"></div>', "", "Dato raro"),
    ],
)
def test_where_the_reference_of_a_product_page_comes_from(html, code, name):
    assert parsing.product_page(html) == {"nombre": name, "codigo": code}


def test_name_of_last_resort():
    assert parsing.name_from_url(f"{BASE}/x/41-toma_corriente_10a.html") == "toma corriente 10a"
