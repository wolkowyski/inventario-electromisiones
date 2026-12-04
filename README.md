# Inventario Electro Misiones

[![Tests](https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/tests.yml/badge.svg)](https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/tests.yml)
[![Ejecutable](https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/exe.yml/badge.svg)](https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/exe.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Extrae el catálogo completo de una tienda PrestaShop (referencia, nombre y enlace de cada artículo) y lo entrega en un PDF para imprimir y buscar, un CSV para Excel y un reporte de qué cambió desde la última corrida.**

Lo hice para un cliente real: [Electro Misiones](https://www.electromisiones.com.ar), una casa de materiales eléctricos con miles de artículos en su tienda online (solo la categoría *Materiales eléctricos* tiene más de 4.000).

**[Descargar para Windows](https://github.com/wolkowyski/inventario-electromisiones/releases/latest)**: un único `.exe`, sin instalar Python. Lo compila GitHub Actions a partir del código de cada versión y va acompañado de su suma SHA-256.

| Tema oscuro | Tema claro |
|---|---|
| ![Interfaz en tema oscuro](docs/captura-oscuro.png) | ![Interfaz en tema claro](docs/captura-claro.png) |

## Qué hace

1. **Detecta las categorías** leyendo el menú de la tienda.
2. **Recorre los listados en paralelo** usando el endpoint JSON que PrestaShop expone para su paginación. Si una categoría no responde JSON, lee el HTML.
3. **Busca en el `sitemap.xml`** los artículos que no aparecen en ningún menú.
4. **Lee la ficha individual** solo de los artículos que no traen la referencia en el listado. Prueba cuatro fuentes en orden: el JSON `data-product`, el marcado de la ficha, el `ld+json` y el texto "Referencia:".
5. **Exporta** los resultados y compara con la corrida anterior.

| Archivo | Contenido |
|---|---|
| `inventario_electromisiones.pdf` | Tabla A–Z con referencia y nombre, encabezado y número de página en cada hoja. Se puede buscar con `Ctrl + F` |
| `inventario_electromisiones.csv` | Referencia, nombre y URL, separado por `;` y en UTF-8 con BOM para que Excel muestre bien las tildes |
| `cambios_inventario.csv` | A partir de la segunda corrida: cada **alta**, **baja** y **modificación** (con la referencia y el nombre anteriores) |

Si la corrida se corta o se cancela, el progreso queda guardado y la siguiente retoma desde ahí, salvo que se elija *Empezar de cero*.

## Uso

**Interfaz:** abrí el `.exe` (o `python inventario_gui.py`), elegí la carpeta de salida y tocá **Generar inventario**. La vista previa muestra el PDF mientras se arma y tiene un buscador. En la configuración se cambian la cantidad de conexiones y la URL de la tienda.

**Consola:** el mismo motor, sin ventana.

```bash
python -m pip install -r requirements.txt

python inventario_electromisiones.py --probar                 # prueba rápida, no escribe archivos
python inventario_electromisiones.py --carpeta salida         # corrida completa
python inventario_electromisiones.py --carpeta salida --reiniciar --workers 4
python inventario_electromisiones.py --url https://otra-tienda.com.ar --carpeta otra
```

| Opción | Para qué |
|---|---|
| `--carpeta` | Dónde guardar PDF, CSV y progreso (por defecto, la carpeta actual) |
| `--workers` | Conexiones simultáneas, 8 por defecto. Bajalo si la tienda responde 429 o 403 |
| `--url` | Otra tienda PrestaShop |
| `--reiniciar` | Descartar el progreso guardado |
| `--probar` | Leer una página de una categoría y tres fichas para comprobar que todo funciona |

`Ctrl + C` cancela y guarda el progreso.

## Cómo está hecho

```mermaid
flowchart LR
    GUI[inventario_gui.py<br/>Tkinter] -- eventos --> Q[(cola)]
    CLI[consola] -- eventos --> Q
    GUI & CLI --> M[ejecutar<br/>inventario_electromisiones.py]
    M --> C[categorías] --> L[listados<br/>ThreadPoolExecutor] --> S[sitemap] --> F[fichas<br/>ThreadPoolExecutor] --> E[PDF · CSV · cambios]
    M -. progreso .-> Q
```

- **Motor e interfaz separados.** Todo el recorrido vive en `inventario_electromisiones.py` y avisa su avance con eventos en una cola. La interfaz solo los dibuja, y la consola los imprime. Por eso se puede probar sin abrir ninguna ventana.
- **Concurrencia con límite.** Los listados y las fichas se piden con un `ThreadPoolExecutor` de N conexiones, sobre una `requests.Session` con reintentos y espera exponencial ante 429/5xx, que respeta el `Retry-After` del servidor.
- **Progreso a prueba de cortes.** El avance se guarda en JSON con escritura atómica (archivo temporal + `os.replace`).
- **Interfaz en Tkinter puro**, sin dependencias externas: tema oscuro y claro, escalado para pantallas 4K y vista previa animada del PDF.

```text
inventario_electromisiones.py   motor: red, parseo, recorrido completo, PDF/CSV y CLI
inventario_gui.py               interfaz Tkinter
tests/                          30 tests contra una tienda PrestaShop simulada, sin red
requirements*.txt               app · desarrollo (pytest, ruff) · compilación (PyInstaller)
```

## Desarrollo

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
ruff check . && ruff format --check .
```

Los tests levantan una tienda falsa en memoria: categorías con JSON paginado y con HTML, sitemaps anidados y fichas con cada forma de publicar la referencia. Prueban el recorrido completo, el reporte de cambios entre dos corridas, la cancelación, el reintento con progreso guardado, la tienda caída y la CLI. Corren en Ubuntu y Windows con Python 3.11 y 3.14.

Para compilar el `.exe` a mano (GitHub Actions lo hace solo al publicar una versión):

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconsole --onefile --name InventarioElectroMisiones inventario_gui.py
```

## Límites

- Depende del endpoint JSON de listados de PrestaShop (con respaldo en HTML) y del marcado de sus fichas. Está probado contra la tienda de Electro Misiones; otra tienda con un tema muy modificado puede necesitar ajustes.
- Extrae referencia, nombre y URL. **No toma precios ni stock.**
- El `.exe` no está firmado: Windows SmartScreen puede pedir *Más información → Ejecutar de todas formas*.

## Licencia

[MIT](LICENSE).

---

Parte del portafolio de [Braian Wolkowyski](https://github.com/wolkowyski).
