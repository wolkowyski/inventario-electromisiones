"""Turns what a PrestaShop store answers into data. No network here."""

import json
import re
from html import unescape
from urllib.parse import urljoin, urlparse

CATEGORY_PATH = re.compile(r"^/(\d+)-[\w\-]+$")
PRODUCT_PATH = re.compile(r"/(\d+)-[^/]+\.html$")
LOC = re.compile(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)")
DETAILS = re.compile(r'id="product-details"[^>]*?data-product="([^"]*)"')
# "REF" has to be a word on its own: in "REFLECTOR LED" there is no reference. Without a colon, it needs a digit
LABELLED = re.compile(r"\b(?:Referencia|REF)\b\.?\s*(?::\s*|(?=\S*\d))([A-Za-z0-9][\w\-./]{1,40})")


def host_of(url):
    return urlparse(url).netloc.lower().removeprefix("www.")


def product_id(url):
    m = PRODUCT_PATH.search(urlparse(url).path)
    return m.group(1) if m else ""


def clean_url(url, base):
    return urljoin(base + "/", url.strip()).split("#")[0].split("?")[0]


def clean_text(text):
    return " ".join(str(text).split())


def product(url, name="", code=""):
    # These names are the ones in the saved files: changing them would lose the previous inventories
    return {"url": url, "nombre": clean_text(name), "codigo": str(code).strip()}


def links(html, base):
    """Addresses of the store that the page links to."""
    from bs4 import BeautifulSoup, SoupStrainer

    soup = BeautifulSoup(html, "lxml", parse_only=SoupStrainer("a", href=True))
    urls = (clean_url(a["href"], base) for a in soup.find_all("a"))
    return [u for u in urls if host_of(u) == host_of(base)]


def categories(html, base):
    found = {"2": f"{base}/2-inicio"}
    for url in links(html, base):
        if m := CATEGORY_PATH.match(urlparse(url).path):
            found[m.group(1)] = url
    return found


def listing_from_json(data, base):
    """Products of one page of a listing and how many pages it has (0 if it does not say)."""
    products = {}
    for item in data.get("products") or []:
        url = clean_url(item.get("url") or item.get("canonical_url") or "", base)
        if pid := str(item.get("id_product") or "") or product_id(url):
            code = item.get("reference") or item.get("reference_to_display") or ""
            products[pid] = product(url, item.get("name") or "", code)
    return products, int((data.get("pagination") or {}).get("pages_count") or 0)


def listing_from_html(html, base):
    return {pid: product(url) for url in links(html, base) if (pid := product_id(url))}, 0


def sitemap(xml, base):
    """Other sitemaps and products (id: address) that this one lists."""
    urls = [unescape(u) for u in LOC.findall(xml)]
    urls = [u for u in urls if host_of(u) == host_of(base)]
    nested = [u for u in urls if urlparse(u).path.endswith(".xml")]
    return nested, {pid: clean_url(u, base) for u in urls if (pid := product_id(u))}


def product_page(html):
    """Name and reference of a product, from the most reliable source to the least."""
    # The standard theme has everything in one attribute: reading it saves parsing half a megabyte of HTML
    if m := DETAILS.search(html):
        name, code = _from_details(unescape(m.group(1)))
        if name and code:
            return {"nombre": name, "codigo": code}

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    details = soup.select_one("#product-details[data-product]") or soup.select_one("[data-product]")
    name, code = _from_details(details["data-product"]) if details else ("", "")
    code = code or _from_markup(soup) or _from_json_ld(soup) or _from_text(soup)
    if not name and (h1 := soup.find("h1")):
        name = clean_text(h1.get_text(" "))
    return {"nombre": name, "codigo": code}


def _from_details(text):
    try:
        data = json.loads(text)
    except ValueError:
        return "", ""
    if not isinstance(data, dict):
        return "", ""
    return clean_text(data.get("name") or ""), str(
        data.get("reference") or data.get("reference_to_display") or ""
    ).strip()


def _from_markup(soup):
    for selector in (".product-reference span", "#product_reference span", '[itemprop="sku"]'):
        if (tag := soup.select_one(selector)) and (code := tag.get("content") or tag.get_text(strip=True)):
            return code.strip()
    return ""


def _from_json_ld(soup):
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and item.get("sku"):
                return str(item["sku"]).strip()
    return ""


def _from_text(soup):
    m = LABELLED.search(soup.get_text(" ", strip=True))
    return m.group(1) if m else ""


def name_from_url(url):
    """Last resort for a product without a name."""
    slug = urlparse(url).path.rsplit("/", 1)[-1].removesuffix(".html")
    return slug.split("-", 1)[-1].replace("_", " ").replace("-", " ")
