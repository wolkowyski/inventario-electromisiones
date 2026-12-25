#!/usr/bin/env python3
"""Window: python inventario_gui.py

With arguments it works like the console. That way the .exe, which has no console, can also run on its own from the
Windows Task Scheduler: InventarioElectroMisiones.exe --carpeta "D:\\Inventario" --reiniciar
"""

import sys

if __name__ == "__main__":
    if len(sys.argv) > 1:
        from inventario.cli import main
    else:
        from inventario.ui.app import main
    sys.exit(main())
