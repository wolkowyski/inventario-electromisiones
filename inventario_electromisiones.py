#!/usr/bin/env python3
"""
Motor de extracción para Inventario Electro Misiones (PrestaShop).
Genera PDF y CSV, y gestiona el histórico para comparar cambios.
"""

import argparse
import csv
import json
import os
import re
import sys
import threading
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from fpdf import FPDF
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = "https://www.electromisiones.com.ar"
DOMINIO = "electromisiones.com.ar"
PROGRESO = "progreso_inventario.json"
HISTORICO = "inventario_anterior.json"
PDF_OUT = "inventario_electromisiones.pdf"
CSV_OUT = "inventario_electromisiones.csv"
CAMBIOS_OUT = "cambios_inventario.csv"

TIMEOUT = (8, 25)
MAX_PAGINAS = 150
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
JSON_HEADERS = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
}

RE_CAT = re.compile(r"^/(\d+)-[\w\-]+$")
RE_PROD = re.compile(r"/(\d+)-[^/]+\.html$")

ERRORES = []
SESION = requests.Session()


def sopa(html):
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def configurar_sesion(workers):
    SESION.headers.update({"User-Agent": UA, "Accept-Language": "es-AR,es;q=0.9"})
    retry = Retry(
        total=3,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        respect_retry_after_header=True,  # si el sitio pide esperar (429), se respeta
    )
    adapter = HTTPAdapter(pool_connections=workers, pool_maxsize=workers, max_retries=retry)
    SESION.mount("https://", adapter)
    SESION.mount("http://", adapter)


def configurar_sitio(url):
    """Apunta el motor a otra tienda PrestaShop (por defecto, Electro Misiones)."""
    global BASE, DOMINIO
    BASE = url.rstrip("/")
    DOMINIO = urlparse(BASE).netloc.lower().replace("www.", "")


def get(url, **kw):
    try:
        r = SESION.get(url, timeout=TIMEOUT, **kw)
        if r.status_code in (403, 429):
            ERRORES.append(f"HTTP {r.status_code}: {url}")
        return r
    except requests.RequestException as e:
        ERRORES.append(f"{type(e).__name__}: {url}")
        return None


def limpiar_url(u):
    return urljoin(BASE + "/", u.strip()).split("#")[0].split("?")[0]


def limpiar_txt(s):
    return " ".join(str(s).split())


def es_del_sitio(u):
    return urlparse(u).netloc.lower().replace("www.", "") == DOMINIO


def id_de_producto(url):
    m = RE_PROD.search(urlparse(url).path)
    return m.group(1) if m else ""


def descubrir_categorias():
    cats = {"2": f"{BASE}/2-inicio"}
    r = get(BASE)
    if r is not None and r.status_code == 200:
        soup = sopa(r.text)
        for a in soup.find_all("a", href=True):
            u = limpiar_url(a["href"])
            if not es_del_sitio(u):
                continue
            m = RE_CAT.match(urlparse(u).path)
            if m:
                cats[m.group(1)] = u
    return cats


def escanear_categoria(url, max_paginas=MAX_PAGINAS):
    hallados = {}
    pagina = 1
    while pagina <= max_paginas:
        r = get(url, params={"page": pagina, "resultsPerPage": 36}, headers=JSON_HEADERS)
        if r is None or r.status_code != 200:
            break
        nuevos = 0

        if "json" in r.headers.get("Content-Type", "").lower():
            try:
                data = r.json()
            except ValueError:
                break
            lista = data.get("products") or []
            for it in lista:
                link = limpiar_url(it.get("url") or it.get("canonical_url") or "")
                pid = str(it.get("id_product") or "") or id_de_producto(link)
                if not pid or pid in hallados:
                    continue
                ref = it.get("reference") or it.get("reference_to_display") or ""
                hallados[pid] = {
                    "url": link,
                    "nombre": limpiar_txt(it.get("name") or ""),
                    "codigo": str(ref).strip(),
                }
                nuevos += 1
            paginas_total = (data.get("pagination") or {}).get("pages_count")
            if not lista or nuevos == 0:
                break
            if paginas_total and pagina >= int(paginas_total):
                break
        else:
            soup = sopa(r.text)
            for a in soup.find_all("a", href=True):
                link = limpiar_url(a["href"])
                pid = id_de_producto(link)
                if pid and es_del_sitio(link) and pid not in hallados:
                    hallados[pid] = {"url": link, "nombre": "", "codigo": ""}
                    nuevos += 1
            if nuevos == 0:
                break
        pagina += 1
    return hallados


def urls_desde_sitemap():
    encontrados, vistos = {}, set()
    pendientes = [f"{BASE}/1_index_sitemap.xml", f"{BASE}/sitemap.xml"]
    while pendientes:
        u = pendientes.pop()
        if u in vistos:
            continue
        vistos.add(u)
        r = get(u)
        if r is None or r.status_code != 200:
            continue
        for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", r.text):
            loc = loc.replace("&amp;", "&")
            if urlparse(loc).path.endswith(".xml"):
                pendientes.append(loc)
            else:
                pid = id_de_producto(loc)
                if pid and es_del_sitio(loc):
                    encontrados[pid] = limpiar_url(loc)
    return encontrados


def extraer_ficha(url):
    r = get(url)
    if r is None or r.status_code != 200:
        return None
    soup = sopa(r.text)
    nombre, codigo = "", ""

    el = soup.select_one("#product-details[data-product]") or soup.select_one("[data-product]")
    if el:
        try:
            d = json.loads(el["data-product"])
            codigo = str(d.get("reference") or d.get("reference_to_display") or "").strip()
            nombre = d.get("name") or ""
        except (ValueError, TypeError):
            pass

    if not codigo:
        for sel in (".product-reference span", "#product_reference span", '[itemprop="sku"]'):
            e = soup.select_one(sel)
            if e:
                codigo = (e.get("content") or e.get_text(strip=True) or "").strip()
                if codigo:
                    break

    if not codigo:
        for sc in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(sc.string or "")
            except ValueError:
                continue
            for d in data if isinstance(data, list) else [data]:
                if isinstance(d, dict) and d.get("sku"):
                    codigo = str(d["sku"]).strip()
                    break
            if codigo:
                break

    if not codigo:
        m = re.search(r"(?:Referencia|REF\.?)\s*:?\s*([A-Za-z0-9][\w\-./]{1,40})", soup.get_text(" ", strip=True))
        if m:
            codigo = m.group(1)

    if not nombre:
        h1 = soup.find("h1")
        nombre = h1.get_text(strip=True) if h1 else ""
    if not (nombre or codigo):
        return None
    return {"nombre": limpiar_txt(nombre), "codigo": codigo}


def cargar(ruta=PROGRESO):
    if os.path.exists(ruta):
        try:
            with open(ruta, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            pass
    return {}


def guardar(prods, ruta=PROGRESO):
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(prods, f, ensure_ascii=False)
    os.replace(tmp, ruta)


def fusionar(prods, nuevos):
    for pid, d in nuevos.items():
        actual = prods.setdefault(pid, {"url": d["url"], "nombre": "", "codigo": ""})
        for k in ("nombre", "codigo"):
            if d.get(k) and not actual.get(k):
                actual[k] = d[k]


def calcular_diferencias(anterior, actual):
    """Compara el inventario actual con el anterior por ID de producto.

    Devuelve los conteos (nuevos, bajas, modificados) y, en "detalle", cada cambio.
    """
    if not anterior:
        return {"nuevos": len(actual), "bajas": 0, "modificados": 0, "hay_anterior": False, "detalle": []}
    detalle = []
    for pid, act in actual.items():
        ant = anterior.get(pid)
        if ant is None:
            detalle.append({"tipo": "alta", "id": pid, "antes": None, "ahora": act})
        elif ant.get("codigo") != act.get("codigo") or ant.get("nombre") != act.get("nombre"):
            detalle.append({"tipo": "modificado", "id": pid, "antes": ant, "ahora": act})
    for pid, ant in anterior.items():
        if pid not in actual:
            detalle.append({"tipo": "baja", "id": pid, "antes": ant, "ahora": None})
    conteo = {t: sum(1 for d in detalle if d["tipo"] == t) for t in ("alta", "baja", "modificado")}
    return {
        "nuevos": conteo["alta"],
        "bajas": conteo["baja"],
        "modificados": conteo["modificado"],
        "hay_anterior": True,
        "detalle": detalle,
    }


def generar_reporte_cambios(detalle, salida=CAMBIOS_OUT):
    """CSV con cada alta, baja y modificación respecto de la corrida anterior."""
    orden = {"alta": 0, "baja": 1, "modificado": 2}

    def clave(d):
        return orden[d["tipo"]], (d["ahora"] or d["antes"]).get("nombre", "").lower()

    with open(salida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["cambio", "referencia", "nombre", "referencia_anterior", "nombre_anterior", "url"])
        for d in sorted(detalle, key=clave):
            antes = d["antes"] or {}
            actual = d["ahora"] or antes
            mod = d["tipo"] == "modificado"
            w.writerow(
                [
                    d["tipo"],
                    actual.get("codigo", ""),
                    actual.get("nombre", ""),
                    antes.get("codigo", "") if mod else "",
                    antes.get("nombre", "") if mod else "",
                    actual.get("url", ""),
                ]
            )


_TRANS = str.maketrans(
    {
        "–": "-",
        "—": "-",
        "“": '"',
        "”": '"',
        "‘": "'",
        "’": "'",
        "″": '"',
        "′": "'",
        "Ω": "Ohm",
        "…": "...",
        "•": "-",
        "≥": ">=",
        "≤": "<=",
        "\u00a0": " ",
    }
)


def a_latin1(s):
    return s.translate(_TRANS).encode("latin-1", "replace").decode("latin-1")


class InventarioPDF(FPDF):
    def __init__(self, total):
        super().__init__()
        self.total = total

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.cell(
            0,
            6,
            f"Inventario Electro Misiones - {self.total} articulos (Referencia / Nombre)",
            new_x="LMARGIN",
            new_y="NEXT",
            align="C",
        )
        self.set_font("Helvetica", "B", 8)
        self.set_fill_color(230, 230, 230)
        self.cell(30, 6, "Referencia", border=1, fill=True)
        self.cell(165, 6, "Nombre del articulo", border=1, new_x="LMARGIN", new_y="NEXT", fill=True)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 7)
        self.cell(0, 8, f"Pagina {self.page_no()}/{{nb}} - Ctrl+F para buscar por nombre o referencia", align="C")


def ajustar(pdf, txt, ancho):
    if pdf.get_string_width(txt) <= ancho:
        return txt
    while txt and pdf.get_string_width(txt + "...") > ancho:
        txt = txt[:-1]
    return txt + "..."


def generar_pdf(lista, salida=PDF_OUT, progreso=None):
    pdf = InventarioPDF(len(lista))
    pdf.set_margins(left=7.5, top=10, right=7.5)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    pdf.set_font("Helvetica", "", 7.5)
    total = len(lista)
    for i, p in enumerate(lista, 1):
        cod = ajustar(pdf, a_latin1(p["codigo"] or "S/REF"), 27.8)
        nom = ajustar(pdf, a_latin1(p["nombre"]), 162.8)
        pdf.cell(30, 5, cod, border=1)
        pdf.cell(165, 5, nom, border=1, new_x="LMARGIN", new_y="NEXT")
        if progreso and (i % 100 == 0 or i == total):
            progreso(i, total, pdf.page_no())
    paginas = pdf.page_no()
    pdf.output(salida)
    return paginas


def generar_csv(lista, salida=CSV_OUT):
    with open(salida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["referencia", "nombre", "url"])
        for p in lista:
            w.writerow([p["codigo"], p["nombre"], p["url"]])


# ── Recorrido completo ────────────────────────────────────────────────────────
# La interfaz y la consola usan las mismas funciones. El avance se informa con
# tuplas en `eventos` (cualquier objeto con .put(), por ejemplo una queue.Queue):
#   ("log", nivel, texto)          ("paso", indice, texto, indeterminado)
#   ("prog", indice, hechos, total, productos, errores, ultimos)
#   ("export", articulos, paginas_estimadas)   ("pdf", escritos, total, pagina, ultimos)
#   ("fin", articulos, sin_ref, errores, ruta_pdf, ultimos_errores, paginas, filas, diferencias)
#   ("cancelado", productos)       ("error", texto)


class Cancelado(Exception):
    pass


def correr(fn, items, workers, on_result, eventos, idx, stop, prods, reciente):
    """Aplica fn a cada item en paralelo e informa el avance cada ~150 ms."""
    total = len(items)
    if not total:
        return
    ex = ThreadPoolExecutor(max_workers=workers)
    futs = {ex.submit(fn, it): it for it in items}
    hechos, ultimo = 0, 0.0
    try:
        for fut in as_completed(futs):
            if stop.is_set():
                raise Cancelado()
            hechos += 1
            try:
                on_result(futs[fut], fut.result())
            except Exception as e:
                ERRORES.append(f"{type(e).__name__}: {e}")
            ahora = time.time()
            if ahora - ultimo > 0.15 or hechos == total:
                ultimo = ahora
                eventos.put(("prog", idx, hechos, total, len(prods), len(ERRORES), list(reciente)))
    finally:
        ex.shutdown(wait=False, cancel_futures=True)


def nombre_desde_url(url):
    """Último recurso para un producto sin nombre: el slug de la URL."""
    return os.path.basename(urlparse(url).path).split("-", 1)[-1].replace(".html", "").replace("_", " ")


def ejecutar(carpeta, workers, reiniciar, eventos, stop, filas_pagina=52):
    """Corrida completa: categorías → listados → sitemap → fichas → PDF, CSV y comparación."""
    prods, reciente = {}, deque(maxlen=48)
    ruta_progreso = os.path.join(carpeta, PROGRESO)
    ruta_historico = os.path.join(carpeta, HISTORICO)

    def log(nivel, txt):
        eventos.put(("log", nivel, txt))

    try:
        ERRORES.clear()
        configurar_sesion(workers)
        anterior = cargar(ruta_historico)

        if reiniciar and os.path.exists(ruta_progreso):
            os.remove(ruta_progreso)
        prods = cargar(ruta_progreso)
        if prods:
            log("info", f"Retomando con {len(prods)} productos guardados")

        eventos.put(("paso", 0, "Detectando categorías del sitio…", True))
        cats = descubrir_categorias()
        if len(cats) <= 1:
            raise RuntimeError("No pude leer el menú del sitio. ¿Hay conexión o la URL es correcta?")
        log("ok", f"{len(cats)} categorías detectadas")
        if stop.is_set():
            raise Cancelado()

        def on_cat(it, res):
            for pid, d in res.items():
                if pid not in prods:
                    reciente.append((d["codigo"], d["nombre"]))
            fusionar(prods, res)

        eventos.put(("paso", 1, "Escaneando listados de productos…", False))
        correr(escanear_categoria, list(cats.values()), workers, on_cat, eventos, 1, stop, prods, reciente)
        guardar(prods, ruta_progreso)
        log("ok", f"{len(prods)} productos únicos encontrados")

        eventos.put(("paso", 2, "Buscando URLs extra en el sitemap…", True))
        extra = urls_desde_sitemap()
        fusionar(prods, {pid: {"url": u, "nombre": "", "codigo": ""} for pid, u in extra.items()})
        guardar(prods, ruta_progreso)
        pend = [(pid, d["url"]) for pid, d in prods.items() if not d.get("codigo")]
        if pend:
            log("info", f"{len(pend)} productos sin referencia en el listado: leyendo fichas")
            eventos.put(("paso", 2, "Leyendo fichas individuales…", False))
            leidas = {"n": 0}

            def on_ficha(it, res):
                if res:
                    fusionar(prods, {it[0]: {"url": it[1], **res}})
                    reciente.append((res["codigo"], res["nombre"] or prods[it[0]]["nombre"]))
                leidas["n"] += 1
                if leidas["n"] % 200 == 0:
                    guardar(prods, ruta_progreso)

            correr(lambda it: extraer_ficha(it[1]), pend, workers, on_ficha, eventos, 2, stop, prods, reciente)
            guardar(prods, ruta_progreso)
        else:
            log("ok", "Todas las referencias vinieron en los listados")

        if stop.is_set():
            raise Cancelado()
        for d in prods.values():
            if not d["nombre"]:
                d["nombre"] = nombre_desde_url(d["url"])
        lista = sorted(prods.values(), key=lambda d: d["nombre"].lower())
        sin_ref = sum(1 for d in lista if not d["codigo"])
        total = len(lista)
        pdf = os.path.join(carpeta, PDF_OUT)

        eventos.put(("paso", 3, "Generando el PDF…", False))
        eventos.put(("export", total, -(-total // filas_pagina)))

        def cb(i, tot, pagina):
            ventana = [(p["codigo"] or "S/REF", p["nombre"]) for p in lista[max(0, i - 48) : i]]
            eventos.put(("pdf", i, tot, pagina, ventana))

        paginas = generar_pdf(lista, pdf, progreso=cb)
        generar_csv(lista, os.path.join(carpeta, CSV_OUT))

        diff = calcular_diferencias(anterior, prods)
        if diff["hay_anterior"]:
            generar_reporte_cambios(diff["detalle"], os.path.join(carpeta, CAMBIOS_OUT))
        guardar(prods, ruta_historico)

        filas = [(p["codigo"] or "S/REF", p["nombre"]) for p in lista]
        eventos.put(("fin", total, sin_ref, len(ERRORES), pdf, list(ERRORES[-3:]), paginas, filas, diff))

    except Cancelado:
        try:
            guardar(prods, ruta_progreso)
        except Exception:
            pass
        eventos.put(("cancelado", len(prods)))
    except Exception as e:
        eventos.put(("error", f"{type(e).__name__}: {e}"))


def probar_sitio(fichas=3):
    """Prueba rápida y sin escribir archivos: detecta categorías, lee 1 página de una y unas fichas."""
    configurar_sesion(2)
    cats = descubrir_categorias()
    if len(cats) <= 1:
        raise RuntimeError("No pude leer el menú del sitio. ¿Hay conexión o la URL es correcta?")
    url_categoria = next(u for cid, u in cats.items() if cid != "2") if len(cats) > 1 else cats["2"]
    productos = escanear_categoria(url_categoria, max_paginas=1)
    muestra = []
    for d in list(productos.values())[:fichas]:
        muestra.append({**d, **(extraer_ficha(d["url"]) or {})})
    return {"categorias": len(cats), "categoria": url_categoria, "productos": len(productos), "muestra": muestra}


class _Consola:
    """Muestra en la terminal los eventos que la interfaz dibuja en pantalla."""

    def __init__(self):
        self.ultimo = 0.0
        self.final = None  # "fin", "cancelado" o "error"

    def put(self, ev):
        tipo = ev[0]
        if tipo in ("fin", "cancelado", "error"):
            self.final = tipo
        if tipo == "log":
            print(f"[{ev[1]}] {ev[2]}")
        elif tipo == "paso":
            print(f"\n── {ev[2]}")
        elif tipo == "prog" and (time.time() - self.ultimo > 2 or ev[2] == ev[3]):
            self.ultimo = time.time()
            print(f"   {ev[2]}/{ev[3]} · {ev[4]} productos · {ev[5]} errores")
        elif tipo == "fin":
            _, total, sin_ref, errores, pdf, ultimos, paginas, _, diff = ev
            print(f"\nListo: {total} artículos, {paginas} páginas → {pdf}")
            if sin_ref:
                print(f"   {sin_ref} sin referencia (salen como S/REF)")
            if diff["hay_anterior"]:
                print(f"   Cambios: +{diff['nuevos']} altas, -{diff['bajas']} bajas, {diff['modificados']} modificados")
            if errores:
                print(f"   {errores} errores de red. Últimos: {ultimos}")
        elif tipo == "cancelado":
            print(f"\nCancelado. Progreso guardado ({ev[1]} productos).")
        elif tipo == "error":
            print(f"\nError: {ev[1]}", file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Genera el inventario (PDF y CSV) de una tienda PrestaShop.")
    ap.add_argument("--carpeta", default=".", help="dónde guardar PDF, CSV y progreso (por defecto, la actual)")
    ap.add_argument("--workers", type=int, default=8, help="conexiones simultáneas (bajalo si hay errores 429/403)")
    ap.add_argument("--url", default=BASE, help=f"tienda PrestaShop (por defecto, {BASE})")
    ap.add_argument("--reiniciar", action="store_true", help="descartar el progreso guardado y empezar de cero")
    ap.add_argument("--probar", action="store_true", help="prueba rápida: 1 página de 1 categoría y 3 fichas")
    args = ap.parse_args(argv)
    configurar_sitio(args.url)
    # Con la salida redirigida a un archivo, Windows usa cp1252 y mostraría mal "→", "…" o las tildes
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    if args.probar:
        r = probar_sitio()
        print(f"{r['categorias']} categorías · {r['productos']} productos en la 1.ª página de {r['categoria']}")
        for p in r["muestra"]:
            print(f"   {p['codigo'] or 'S/REF':<14} {p['nombre']}")
        return 0

    os.makedirs(args.carpeta, exist_ok=True)
    consola, stop = _Consola(), threading.Event()
    hilo = threading.Thread(target=ejecutar, args=(args.carpeta, args.workers, args.reiniciar, consola, stop))
    hilo.start()
    try:
        while hilo.is_alive():
            hilo.join(0.2)
    except KeyboardInterrupt:
        print("\nCancelando… (se guarda el progreso)")
        stop.set()
        hilo.join()
    return {"fin": 0, "cancelado": 130}.get(consola.final, 1)


if __name__ == "__main__":
    sys.exit(main())
