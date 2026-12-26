#!/usr/bin/env python3
"""Window: python inventario_gui.py

With arguments it works like the console. That way the program that is downloaded can also run on its own, from the
Windows Task Scheduler or from cron: InventarioElectroMisiones.exe --carpeta "D:\\Inventario" --reiniciar
"""

import sys

from inventario.system import release_libraries

if __name__ == "__main__":
    release_libraries()
    if len(sys.argv) > 1:
        from inventario.cli import main
    else:
        from inventario.ui.app import main
    sys.exit(main())
