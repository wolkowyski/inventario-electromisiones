"""Uses the downloaded program as somebody would: opens its window and makes a whole inventory of the invented store.

    python tools/standalone/check.py dist/InventarioElectroMisiones.exe          (or the program of the Linux folder)

It runs with any Python; the program it checks must not need one."""

import csv
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

STORE = Path(__file__).resolve().parents[1] / "demo_store.py"
TITLE = "Inventario Electro Misiones"
PRODUCTS = 600


def window_is_open():
    if sys.platform == "win32":
        import ctypes

        return bool(ctypes.windll.user32.FindWindowW(None, TITLE))
    return subprocess.run(["xwininfo", "-name", TITLE], capture_output=True).returncode == 0


def wait_for(what, seconds, said):
    limit = time.monotonic() + seconds
    while not what():
        assert time.monotonic() < limit, said
        time.sleep(0.2)


def store_answers():
    try:
        return urllib.request.urlopen("http://127.0.0.1:8100/", timeout=2).status == 200
    except OSError:
        return False


def main(program):
    program = str(Path(program).resolve())
    with tempfile.TemporaryDirectory(prefix="inventario ñ ", ignore_cleanup_errors=True) as home:
        environment = {**os.environ, "HOME": home, "USERPROFILE": home}  # not the settings of the person
        began = time.monotonic()
        window = subprocess.Popen([program], env=environment)
        wait_for(window_is_open, 90, "the window did not open")
        print(f"ok   the window opens in {time.monotonic() - began:.1f} s", flush=True)
        if sys.platform == "win32":  # the .exe is two processes: the one that unpacks it and the program
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(window.pid)], capture_output=True)
        else:
            window.kill()

        store = subprocess.Popen([sys.executable, str(STORE), "--products", str(PRODUCTS), "--delay", "5"])
        try:
            wait_for(store_answers, 30, "the invented store did not start")
            command = [program, "--url", "http://127.0.0.1:8100", "--carpeta", home + "/salida", "--reiniciar"]
            code = subprocess.run(command, env=environment, timeout=120).returncode
            assert code == 0, f"it ended with code {code}"
        finally:
            store.kill()
        with open(home + "/salida/inventario_electromisiones.csv", encoding="utf-8-sig") as file:
            rows = len(list(csv.reader(file, delimiter=";"))) - 1
        assert rows == PRODUCTS, f"there are {rows} articles"
        pages = Path(home, "salida/inventario_electromisiones.pdf").stat().st_size
        assert pages > 10_000, f"the PDF has {pages} bytes"
    print(f"ok   a whole inventory of {PRODUCTS} articles")


if __name__ == "__main__":
    main(sys.argv[1])
