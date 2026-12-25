"""The console: the same run as the window, printed."""

import argparse
import os
import sys
import threading
import time

from inventario import export
from inventario.run import STAGES, Run
from inventario.store import DEFAULT_URL, Store, normalize_url


class Console:
    """Prints the events that the window draws."""

    def __init__(self):
        self.ended = None  # "done", "cancelled" or "error"
        self._printed = 0.0

    def put(self, event):
        kind, *values = event
        if kind in ("done", "cancelled", "error"):
            self.ended = kind
        getattr(self, f"_{kind}")(*values)

    def _stage(self, index):
        print(f"\n{index + 1}/{len(STAGES)} {STAGES[index]}")

    def _stage_done(self, index, text):
        print(f"    {text}")

    def _progress(self, done, total, products, errors, new):
        if time.monotonic() - self._printed > 2:
            self._printed = time.monotonic()
            print(f"    {done}/{total}, {products} artículos" + (f", {errors} errores" if errors else ""))

    def _log(self, level, text):
        print(f"    {'Atención: ' if level == 'warn' else ''}{text}")

    def _done(self, r):
        print(f"\nListo: {len(r.products)} artículos en {r.seconds:.0f} s, en {os.path.abspath(r.folder)}")
        if missing := sum(not p["codigo"] for p in r.products):
            print(f"    {missing} sin referencia (salen como {export.NO_CODE})")
        if r.compared:
            count = {kind: sum(c.kind == kind for c in r.changes) for kind in ("alta", "baja", "modificado")}
            print(f"    Cambios: {count['alta']} altas, {count['baja']} bajas, {count['modificado']} modificados")
        for error in r.errors[-3:]:
            print(f"    No respondió: {error}")

    def _cancelled(self, products):
        print(f"\nCancelado. Se leyeron {products} artículos: la próxima corrida sigue desde ahí.")

    def _error(self, text):
        print(f"\nError: {text}", file=sys.stderr)


def probe(url):
    """Reads one page of a category and three products, without writing anything."""
    store = Store(url, workers=2)
    categories = store.categories() or {}
    category = next((u for cid, u in categories.items() if cid != "2"), None)
    if not category:
        print("Error: no pude leer el menú de la tienda. Revisá la conexión y la dirección.", file=sys.stderr)
        return 1
    products, _ = store.listing(category) or ({}, 0)
    print(f"{len(categories)} categorías, {len(products)} artículos en la primera página de {category}")
    for p in list(products.values())[:3]:
        found = store.product_page(p["url"]) or p
        print(f"    {p['codigo'] or found['codigo'] or export.NO_CODE:<14} {p['nombre'] or found['nombre']}")
    return 0


def positive(text):
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("tiene que ser 1 o más")
    return number


def store_url(text):
    if not (url := normalize_url(text)):
        raise argparse.ArgumentTypeError("no es una dirección válida. Ejemplo: https://www.tienda.com.ar")
    return url


def main(argv=None):
    # With the output sent to a file, Windows would write the accents in another encoding
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(description="Genera el inventario (PDF y CSV) de una tienda PrestaShop.")
    ap.add_argument("--carpeta", default=".", help="dónde guardar los archivos (por defecto, la carpeta actual)")
    ap.add_argument("--workers", type=positive, default=8, help="pedidos a la vez (bajalo si hay errores 429 o 403)")
    ap.add_argument(
        "--url", type=store_url, default=DEFAULT_URL, help=f"tienda PrestaShop (por defecto, {DEFAULT_URL})"
    )
    ap.add_argument("--reiniciar", action="store_true", help="no retomar la corrida que quedó sin terminar")
    ap.add_argument("--probar", action="store_true", help="leer una página y tres fichas, sin escribir archivos")
    args = ap.parse_args(argv)

    if args.probar:
        return probe(args.url)

    os.makedirs(args.carpeta, exist_ok=True)
    console, stop = Console(), threading.Event()
    run = Run(args.carpeta, args.url, console, args.workers, resume=not args.reiniciar, stop=stop)
    thread = threading.Thread(target=run.start)
    thread.start()
    try:
        while thread.is_alive():
            thread.join(0.2)
    except KeyboardInterrupt:
        print("\nCancelando…")
        stop.set()
        thread.join()
    return {"done": 0, "cancelled": 130}.get(console.ended, 1)
