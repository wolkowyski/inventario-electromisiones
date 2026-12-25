"""A made-up PrestaShop store on this computer, to try the app and test it without touching a real one.

    python tools/demo_store.py
    python inventario_electromisiones.py --url http://127.0.0.1:8100 --carpeta demo

Every product is invented. It answers what a PrestaShop store answers: the menu, the listings in JSON or
HTML, the product pages, the sitemaps, and the 429 of a server that asks for a break (--limit).
"""

import argparse
import json
import random
import re
import threading
import time
import unicodedata
from collections import deque
from dataclasses import dataclass
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import product as combine
from urllib.parse import parse_qs, urlparse

PER_PAGE = 36
HTML, XML = "text/html; charset=utf-8", "application/xml"

# Where the store shows a reference. "listing" is the usual case; the rest force the app to read the product page
LISTING, DETAILS, SKU, LABEL, NONE = "listing", "details", "sku", "label", "none"


@dataclass
class Product:
    id: int
    name: str
    reference: str
    categories: tuple = ()  # empty: only the sitemap knows it
    shows: str = LISTING

    @property
    def path(self):
        return f"/articulos/{self.id}-{slug(self.name)}.html"


def slug(text):
    plain = unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", plain).strip("_")


class Store:
    """`categories` maps each id to its name. Tests change the attributes while the store is running."""

    def __init__(self, categories, products, html_only=()):
        self.categories, self.products, self.html_only = dict(categories), list(products), set(html_only)
        self.delay = 0.0  # seconds each answer takes
        self.limit = 0  # requests per second before answering 429; 0 is no limit
        self.fault = None  # function(path, page) -> (status, headers), or None to answer normally. Status 0 hangs up
        self.requests = []
        self._recent, self._lock = deque(), threading.Lock()

    # ── what each address answers: status, type and body ──

    def answer(self, path, page, wants_json):
        if path == "/":
            links = "".join(f'<li><a href="/{i}-{slug(n)}">{escape(n)}</a></li>' for i, n in self.categories.items())
            return 200, HTML, f'<ul>{links}</ul><a href="/content/4-quienes_somos">Quiénes somos</a>'
        if path == "/1_index_sitemap.xml":
            return 200, XML, f"<sitemapindex><loc>{self.url}/1_es_0_sitemap.xml</loc></sitemapindex>"
        if path == "/1_es_0_sitemap.xml":
            # The official module wraps the addresses in CDATA when friendly URLs are on
            return 200, XML, "".join(f"<url><loc><![CDATA[{self.url}{p.path}]]></loc></url>" for p in self.products)
        if (m := re.match(r"/(\d+)-[\w-]+$", path)) and (int(m[1]) in self.categories or m[1] == "2"):
            return self.listing(int(m[1]), page, wants_json)
        for p in self.products:
            if p.path == path:
                return 200, HTML, f"<h1>{escape(p.name)}</h1>{self.details(p)}"
        return 404, HTML, "<h1>No encontramos esta página</h1>"

    def listing(self, category, page, wants_json):
        found = [p for p in self.products if category in p.categories]
        shown = found[(page - 1) * PER_PAGE : page * PER_PAGE]
        if category in self.html_only or not wants_json:
            return 200, HTML, "".join(f'<a href="{p.path}">{escape(p.name)}</a>' for p in shown)
        rows = [
            {
                "id_product": p.id,
                "name": p.name,
                "url": self.url + p.path,
                "reference": p.reference * (p.shows == LISTING),
            }
            for p in shown
        ]
        pagination = {"total_items": len(found), "pages_count": max(1, -(-len(found) // PER_PAGE))}
        return 200, "application/json", json.dumps({"products": rows, "pagination": pagination})

    def details(self, p):
        if p.shows == SKU:
            return f'<script type="application/ld+json">{json.dumps({"@type": "Product", "sku": p.reference})}</script>'
        if p.shows == LABEL:
            return f"<p>Referencia: {escape(p.reference)}</p>"
        if p.shows == NONE:
            return "<p>Consultá la disponibilidad en el local.</p>"
        data = json.dumps({"name": p.name, "reference": p.reference})
        return f'<div id="product-details" data-product="{escape(data)}"></div>'

    # ── server ──

    def too_many(self):
        with self._lock:
            now = time.monotonic()
            while self._recent and now - self._recent[0] > 1:
                self._recent.popleft()
            if len(self._recent) >= self.limit:
                return True
            self._recent.append(now)
            return False

    def start(self, port=0):
        store = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            disable_nagle_algorithm = True

            def do_GET(self):
                url = urlparse(self.path)
                query = parse_qs(url.query)
                page = int(query.get("page", ["1"])[0])
                store.requests.append(self.path)
                time.sleep(store.delay)
                if fault := store.fault and store.fault(url.path, page):
                    return self.reply(fault[0], "text/html", "", fault[1])
                if store.limit and store.too_many():
                    return self.reply(429, "text/html", "", {"Retry-After": "1"})
                if query.get("page") == ["1"]:  # like the real ones: the first page has no number
                    return self.reply(301, "text/html", "", {"Location": self.path.replace("page=1&", "")})
                self.reply(*store.answer(url.path, page, "json" in self.headers.get("Accept", "")))

            def reply(self, status, content_type, body, headers=None):
                if not status:
                    self.close_connection = True
                    return
                data = body.encode()
                self.send_response(status)
                for name, value in {
                    "Content-Type": content_type,
                    "Content-Length": len(data),
                    **(headers or {}),
                }.items():
                    self.send_header(name, str(value))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        class Server(ThreadingHTTPServer):
            daemon_threads = True

            def handle_error(self, request, client_address):
                pass  # the app hung up halfway: it was cancelled

        self.server = Server(("127.0.0.1", port), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        return self

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


# ── the invented catalogue ──

# Category > subcategory > name of the product, and below what goes in each gap
FAMILIES = """
Cables > Unipolares > Cable unipolar {} mm² {} rollo {} m
    1|1,5|2,5|4|6|10|16|25 ; celeste|marrón|negro|rojo|verde y amarillo|blanco ; 25|50|100
Cables > Envainados > Cable tipo taller {} mm² {} x {} m
    2x1|2x1,5|2x2,5|3x1|3x1,5|3x2,5|4x2,5 ; negro|blanco|gris ; 10|25|50|100
Cables > Subterráneos > Cable subterráneo {} mm² {} x {} m
    2x4|3x4|3x6|4x6|4x10|4x16 ; cobre|aluminio ; 10|25|50|100
Tableros > Llaves térmicas > Llave térmica {} x {} A curva {}
    1|2|3|4 ; 6|10|16|20|25|32|40|50|63 ; B|C|D
Tableros > Disyuntores > Disyuntor diferencial {} x {} A {} mA
    2|4 ; 25|40|63|80 ; 10|30|300
Tableros > Contactores > Contactor tripolar {} A bobina {} V {}
    9|12|18|25|32|40|65 ; 24|110|220|380 ; 1 NA|1 NA + 1 NC
Tableros > Gabinetes > Gabinete {} {} módulos {}
    embutir|exterior|estanco ; 4|8|12|18|24|36|48 ; puerta blanca|puerta fumé
Iluminación > Lámparas LED > Lámpara LED {} W {} {}
    5|7|9|12|15|18|20 ; luz cálida|luz neutra|luz fría ; E27|E14|GU10
Iluminación > Reflectores > REFLECTOR LED {} W {} {}
    10|20|30|50|100|150|200 ; luz fría|luz cálida|RGB ; negro|blanco|con sensor
Iluminación > Tubos y plafones > Plafón LED {} W {} {}
    6|12|18|24|36|48 ; redondo|cuadrado ; embutir|aplicar|borde fino
Instalación > Tomas y módulos > Módulo {} {} {}
    toma 10 A|toma 20 A|punto simple|punto combinado|USB doble|tapón ciego|regulador|ficha TV ; blanco|gris|negro|marfil ; línea Norte|línea Sur|línea Este
Instalación > Cajas > Caja {} {} {}
    rectangular|octogonal grande|octogonal chica|mignon|de paso 10x10|de paso 15x15|de paso 20x20 ; PVC|chapa|estanca ; 5x10|embutir|exterior
Instalación > Caños y accesorios > {} {} {}
    Caño rígido 3 m|Caño corrugado 25 m|Curva|Unión|Conector|Grampa ; 16 mm|20 mm|22 mm|25 mm|32 mm|40 mm|50 mm ; gris|blanco|ignífugo
Instalación > Canaletas > Cablecanal {} {} {}
    10x10|14x7|20x10|40x25|60x40|100x50 ; con adhesivo|ranurado|con división ; 2 m blanco|2 m madera|2 m gris
Herramientas > De mano > {} {} {}
    Alicate|Pinza universal|Pinza pelacables|Destornillador plano|Destornillador Phillips|Buscapolo|Tijera ; aislado 1000 V|profesional|compacto ; 6″|7″|8″
Herramientas > Medición > {} {} {}
    Multímetro digital|Pinza amperométrica|Detector de tensión|Medidor de aislación|Luxómetro ; serie 100|serie 300|serie 500 ; con estuche|TRMS|básico
Conexión > Terminales > Terminal {} {} mm² bolsa x {}
    ojal|horquilla|puntera|pala|a compresión ; 1,5|2,5|4|6|10|16|25 ; 10|50|100
Conexión > Borneras > Bornera {} {} mm² {}
    riel DIN|a tornillo|a resorte|de distribución ; 2,5|4|6|10|16 ; gris|azul|tierra
Conexión > Fichas y zapatillas > {} {} {}
    Ficha macho|Ficha hembra|Zapatilla 4 tomas|Zapatilla 6 tomas|Prolongador ; 10 A|20 A ; blanco|negro|con tapa|1,5 m|3 m|5 m
"""


def families():
    lines = FAMILIES.strip().splitlines()
    for heading, gaps in zip(lines[::2], lines[1::2], strict=True):
        yield *heading.split(" > "), [options.strip().split("|") for options in gaps.split(" ; ")]


def demo_catalogue(total=4200, week=1):
    """The same catalogue every time. In week 2 some products left, others came in and others changed."""
    rng = random.Random(33)
    categories, groups, next_id = {}, {}, 3
    for top, sub, _, _ in families():
        for name in (top, (top, sub)):
            if name not in groups:
                groups[name], categories[next_id] = next_id, name if isinstance(name, str) else sub
                next_id += 1
    everything = next_id
    categories[everything] = "Materiales eléctricos"

    base = [
        (template.format(*values), (everything, groups[top], groups[top, sub]))
        for top, sub, template, options in families()
        for values in combine(*options)
    ]
    rng.shuffle(base)
    products = []
    for n in range(total):
        name, where = base[n % len(base)]
        if n >= len(base):
            name += f" serie {'ABCDEFGHJK'[n // len(base) - 1]}"
        shows = rng.choices((LISTING, DETAILS, SKU, LABEL, NONE), (97, 1.4, 0.8, 0.5, 0.3))[0]
        reference = "" if shows == NONE else str(30000 + n * 11 + rng.randrange(11))
        products.append(Product(1000 + n, name, reference, where if n % 160 else (), shows))

    if week > 1:
        gone = set(rng.sample(range(total), total // 300))
        for n in rng.sample(range(total), total // 130):
            p = products[n]
            if n % 3:
                p.name += rng.choice((" nuevo modelo", " reforzado", " x unidad", " con garantía"))
            elif p.reference:
                p.reference += "B"
        products = [p for n, p in enumerate(products) if n not in gone]
        for n in range(total // 180):
            name, where = base[rng.randrange(len(base))]
            products.append(Product(90000 + n, f"{name} línea 2027", str(95000 + n * 7), where))
    return categories, products


def main():
    ap = argparse.ArgumentParser(description="An invented PrestaShop store on this computer.")
    ap.add_argument("--port", type=int, default=8100)
    ap.add_argument("--products", type=int, default=4200)
    ap.add_argument("--delay", type=int, default=150, help="milliseconds each answer takes")
    ap.add_argument("--limit", type=int, default=0, help="requests per second before answering 429")
    ap.add_argument("--week", type=int, default=1, choices=(1, 2), help="2: the same store some days later")
    args = ap.parse_args()
    store = Store(*demo_catalogue(args.products, args.week))
    store.delay, store.limit = args.delay / 1000, args.limit
    store.start(args.port)
    print(f"{len(store.products)} invented products at {store.url} (Ctrl+C to stop)")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        store.stop()


if __name__ == "__main__":
    main()
