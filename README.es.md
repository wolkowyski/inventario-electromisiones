<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/logo-dark.svg"><img src="docs/img/logo-light.svg" alt="Inventario Electro Misiones" width="380"></picture>

# Inventario Electro Misiones

**El catálogo entero de una tienda online, en papel y en una planilla.**

Lee todos los artículos de una tienda PrestaShop y deja un PDF de la A a la Z y un archivo para Excel.<br>Cada vez, además, dice qué entró, qué salió y qué cambió desde la anterior.

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/InventarioElectroMisiones.exe"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/es/download-windows-dark.svg"><img src="docs/img/es/download-windows-light.svg" alt="Descargar para Windows" height="46"></picture></a>
<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/inventario-electromisiones-linux-x64.tar.gz"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/es/download-linux-dark.svg"><img src="docs/img/es/download-linux-light.svg" alt="Descargar para Linux" height="46"></picture></a>

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest"><img src="https://img.shields.io/github/v/release/wolkowyski/inventario-electromisiones?style=flat-square&color=2f81f7&label=versi%C3%B3n" alt="versión"></a>
<a href="https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/wolkowyski/inventario-electromisiones/tests.yml?branch=main&style=flat-square&label=tests" alt="tests"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-6e7681?style=flat-square" alt="licencia: MIT"></a>

<img src="https://img.shields.io/badge/Python%203.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+">
<img src="https://img.shields.io/badge/Tkinter-4B6A88?style=flat-square" alt="Tkinter">
<img src="https://img.shields.io/badge/Requests-5A6B73?style=flat-square" alt="Requests">
<img src="https://img.shields.io/badge/Beautiful%20Soup-5A6B73?style=flat-square" alt="Beautiful Soup">
<img src="https://img.shields.io/badge/fpdf2-5A6B73?style=flat-square" alt="fpdf2">
<img src="https://img.shields.io/badge/Pillow-5A6B73?style=flat-square" alt="Pillow">
<img src="https://img.shields.io/badge/PrestaShop-DF0067?style=flat-square&logo=prestashop&logoColor=white" alt="PrestaShop">
<img src="https://img.shields.io/badge/PyInstaller-4B6A88?style=flat-square" alt="PyInstaller">
<img src="https://img.shields.io/badge/Windows-0078D4?style=flat-square" alt="Windows">
<img src="https://img.shields.io/badge/Linux-444444?style=flat-square&logo=linux&logoColor=white" alt="Linux">
<img src="https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions">

[English](README.md) · **Español**

[El problema](#-el-problema) &nbsp;·&nbsp;
[Qué hace](#-qué-hace) &nbsp;·&nbsp;
[Instalación](#-instalación) &nbsp;·&nbsp;
[Funciones](#-funciones) &nbsp;·&nbsp;
[Línea de comandos](#-línea-de-comandos) &nbsp;·&nbsp;
[Cómo funciona](#-cómo-funciona) &nbsp;·&nbsp;
[Límites](#-límites) &nbsp;·&nbsp;
[Preguntas](#-preguntas)

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/run-phone-dark.webp">
  <source media="(max-width: 600px)" srcset="docs/img/run-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/run-dark.webp">
  <img src="docs/img/run-light.webp" alt="Una corrida entera: los números suben, cada llave se cierra cuando empieza su etapa, el PDF y la tabla se van llenando y al final se prende la lámpara" width="100%">
</picture>

<sub>Una tienda con 4.200 artículos, de principio a fin.</sub>

</div>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/problem-dark.svg"><img src="docs/img/icons/problem-light.svg" alt="" width="26" align="absmiddle"></picture> El problema

| <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/folder-dark.svg"><img src="docs/img/icons/folder-light.svg" alt="" width="36" align="absmiddle"></picture><br>El catálogo está solo en la web | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/branch-dark.svg"><img src="docs/img/icons/branch-light.svg" alt="" width="36" align="absmiddle"></picture><br>Nadie se entera de lo que cambia | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/speed-dark.svg"><img src="docs/img/icons/speed-light.svg" alt="" width="36" align="absmiddle"></picture><br>Es demasiado grande para copiarlo a mano |
|:---:|:---:|:---:|
| Quien atiende el mostrador o toma un pedido por teléfono quiere una lista para recorrer, no miles de páginas. | Entran artículos, salen otros, cambian referencias, y la tienda no avisa cuáles. | La tienda de este cliente tiene 308 categorías en el menú, y una sola lista 4.047 artículos. |

Lo hice para un cliente real: [Electro Misiones](https://www.electromisiones.com.ar), una casa de materiales eléctricos. Sirve para cualquier tienda hecha con PrestaShop.

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/what-dark.svg"><img src="docs/img/icons/what-light.svg" alt="" width="26" align="absmiddle"></picture> Qué hace

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/es/flow-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/img/es/flow-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/es/flow-dark.svg">
  <img src="docs/img/es/flow-light.svg" alt="Las cuatro etapas: qué lee cada una de la tienda y qué obtiene, y los cuatro archivos que quedan en la carpeta" width="100%">
</picture>

Elegís una carpeta y apretás un botón. Recorre el menú de la tienda, cada página de cada categoría y el mapa del sitio, así que también encuentra los artículos que ningún menú muestra. El esquema de la ventana es el de un tablero eléctrico: cada etapa es una llave, y la lámpara se prende cuando el inventario está listo.

Arriba del esquema, cuatro instrumentos dicen cuántos artículos van, cuántas páginas lee por segundo, hace cuánto empezó y si alguna página falló. Abajo, una barra se llena con la corrida entera.

| Deja en la carpeta | Qué tiene |
|---|---|
| **PDF** | Referencia y nombre de cada artículo, de la A a la Z<br>`inventario_electromisiones.pdf` |
| **Planilla** | Referencia, nombre y dirección, para Excel<br>`inventario_electromisiones.csv` |
| **Cambios** | Desde la segunda vez: cada alta, baja y modificación<br>`cambios_inventario.csv` |
| **Inventario guardado** | Contra lo que compara la próxima corrida<br>`inventario_anterior.json` |

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/install-dark.svg"><img src="docs/img/icons/install-light.svg" alt="" width="26" align="absmiddle"></picture> Instalación

<details open>
<summary><b>Windows 10 y 11</b></summary>

Bajá [InventarioElectroMisiones.exe](https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/InventarioElectroMisiones.exe) y abrilo. Es un solo archivo, sin instalador, y no hace falta tener Python.

No está firmado, así que la primera vez Windows puede mostrar un aviso: elegí *Más información → Ejecutar de todas formas*. La suma SHA-256 de cada archivo está en [Releases](https://github.com/wolkowyski/inventario-electromisiones/releases/latest).

</details>

<details>
<summary><b>Linux</b></summary>

No hace falta tener Python.

```bash
curl -LO https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/inventario-electromisiones-linux-x64.tar.gz
tar xzf inventario-electromisiones-linux-x64.tar.gz
./inventario-electromisiones-linux-x64/inventario-electromisiones
```

Es para PC de 64 bits con escritorio y glibc 2.35 o más nueva. Cada cambio lo abre en Ubuntu 22.04 y en Debian 12.

</details>

<details>
<summary><b>Desde el código</b></summary>

```bash
git clone https://github.com/wolkowyski/inventario-electromisiones.git
cd inventario-electromisiones
python -m pip install -r requirements.txt
python inventario_gui.py
```

Hace falta Python 3.11 o más nuevo con Tkinter. En Debian y Ubuntu es el paquete `python3-tk`.

</details>

La primera vez, elegí dónde dejar los archivos y apretá **Generar inventario**. La tienda y cuántos pedidos hacer a la vez están en **Configuración**.

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/features-dark.svg"><img src="docs/img/icons/features-light.svg" alt="" width="26" align="absmiddle"></picture> Funciones

### ¿Dónde está esa lámpara, y qué cambió?

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/changes-phone-dark.webp">
  <source media="(max-width: 600px)" srcset="docs/img/changes-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/changes-dark.webp">
  <img src="docs/img/changes-light.webp" alt="Al escribir lampara 12 calida quedan solo los artículos que coinciden. Después, la pestaña Cambios muestra cada alta, baja y modificación" width="100%">
</picture>

Buscá por cualquier parte del nombre o de la referencia. No importan las tildes, las mayúsculas ni el orden: `lampara 12 calida` encuentra *Lámpara LED 12 W luz cálida E27*. Con doble clic se abre el artículo en la tienda, y las filas que copiás caen en Excel, cada dato en su columna.

**Cambios** muestra lo que entró, lo que salió y lo que cambió desde el inventario anterior, con lo que decía antes. También queda en una planilla, para mandársela a quien actualiza los precios o la estantería.

### ¿Lo puedo imprimir?

<picture>
  <source media="(max-width: 600px)" srcset="docs/img/pdf-phone.webp">
  <img src="docs/img/pdf.webp" alt="Dos páginas del PDF, una grilla con la referencia y el nombre de cada artículo, y la cantidad en el título" width="100%">
</picture>

El PDF está hecho para el papel. Cada página dice en su esquina con qué artículo empieza y con cuál termina, como un diccionario, así encontrás la página sin leerla. En pantalla, el panel lateral tiene un índice por letra y cada nombre abre el artículo en la tienda.

No hace falta abrirlo para saber cómo sale. La pestaña **Vista previa del PDF** lo muestra mientras se lee la tienda, fila por fila; después, cada página que se escribe; y al final, entero, para recorrerlo o buscar en él.

### ¿Y si la tienda falla a la mitad?

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/cut-phone-dark.webp">
  <source media="(max-width: 600px)" srcset="docs/img/cut-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/cut-dark.webp">
  <img src="docs/img/cut-light.webp" alt="La tienda empieza a rechazar los pedidos: la segunda llave se abre en rojo. Al retomar, sigue por las páginas que faltaban" width="100%">
</picture>

Leer cientos de páginas de una tienda ajena quiere decir que alguna va a fallar. La etapa que se corta abre su llave, como hace una térmica, y lo leído queda guardado. La próxima vez pide solo lo que faltaba.

<details>
<summary><b>Qué hace en cada caso</b></summary>

| Qué pasa | Qué hace el programa |
|---|---|
| La tienda pide una pausa (`429`) | Espera todo el programa lo que la tienda diga, dos minutos como mucho, y sigue. |
| Falla una página (`5xx`, conexión cortada) | Prueba hasta cuatro veces, y cada vez espera más. |
| La tienda se cae o lo bloquea (`403`) | Después de diez fallos seguidos se detiene, guarda lo leído y no toca los archivos anteriores. |
| Fallan solo algunas páginas | Termina y lo dice. Los artículos que faltan **no** se informan como bajas, porque no se sabe. |
| Cancelás o cerrás la ventana | Para en el momento y guarda. |
| El PDF está abierto en otro programa | Lo avisa antes de empezar, no después de leer toda la tienda. |
| Un artículo no tiene referencia | Sale como `S/REF`. El programa no inventa una. |

</details>

### Y además

<table><tr><td><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/folder-dark.svg"><img src="docs/img/icons/folder-light.svg" alt="" width="22" align="absmiddle"></picture> &nbsp;<b>Se&nbsp;acuerda</b></td><td>Abre con el último inventario de la carpeta, así buscás sin volver a leer la tienda.</td></tr><tr><td><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/activity-dark.svg"><img src="docs/img/icons/activity-light.svg" alt="" width="22" align="absmiddle"></picture> &nbsp;<b>Solo</b></td><td>El mismo programa funciona sin ventana, para un inventario todos los lunes.</td></tr><tr><td><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/themes-dark.svg"><img src="docs/img/icons/themes-light.svg" alt="" width="22" align="absmiddle"></picture> &nbsp;<b>Claro&nbsp;u&nbsp;oscuro</b></td><td>Como esté tu sistema, o el que elijas, también mientras lee. Todo se puede hacer con el teclado.</td></tr></table>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/terminal-dark.svg"><img src="docs/img/icons/terminal-light.svg" alt="" width="26" align="absmiddle"></picture> Línea de comandos

Con argumentos funciona sin ventana. Desde el código, el comando es `python inventario_electromisiones.py`; desde la descarga, el programa mismo.

```bash
python inventario_electromisiones.py --probar             # una página y tres artículos, no escribe nada
python inventario_electromisiones.py --carpeta salida     # una corrida entera
```

| Opción | Para qué |
|---|---|
| `--carpeta` | Dónde dejar los archivos. Por defecto, la carpeta actual |
| `--url` | Otra tienda PrestaShop |
| `--workers` | Cuántos pedidos a la vez, 8 por defecto. Bajalo si la tienda responde `429` o `403` |
| `--reiniciar` | No retomar la corrida que quedó sin terminar |
| `--probar` | Ver si la tienda se puede leer, sin escribir nada |

Termina con código 0 si llegó al final, 1 si no pudo y 130 si se canceló.

<details>
<summary><b>Un inventario todos los lunes, solo</b></summary>

En Windows, en PowerShell, con tus rutas:

```powershell
$run = New-ScheduledTaskAction -Execute "C:\Programas\InventarioElectroMisiones.exe" -Argument '--carpeta "D:\Inventario" --reiniciar'
$when = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8am
Register-ScheduledTask -TaskName "Inventario semanal" -Action $run -Trigger $when
```

En Linux, una línea en `crontab -e`:

```text
0 8 * * 1  ~/inventario-electromisiones-linux-x64/inventario-electromisiones --carpeta ~/Inventario --reiniciar
```

La próxima vez que abras el programa con esa carpeta, el resultado está ahí.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/how-dark.svg"><img src="docs/img/icons/how-light.svg" alt="" width="26" align="absmiddle"></picture> Cómo funciona

La primera página de cada categoría dice cuántas hay, y desde ahí el programa pide ocho páginas a la vez, de cualquier categoría. Una sola puede tener 113 páginas: repartir páginas, y no categorías, mantiene a los ocho ocupados hasta el final. Con 4.200 artículos y una tienda que tarda 0,3 segundos en responder, tarda 34 segundos.

La ventana nunca espera a la red. La corrida vive en otro hilo y cuenta cómo va por una cola, que la consola imprime y la ventana dibuja.

<details>
<summary><b>La conversación con la tienda, paso a paso</b></summary>

```mermaid
sequenceDiagram
    actor P as Persona
    participant V as Ventana
    participant C as Corrida (otro hilo)
    participant T as Tienda
    P->>V: Actualizar inventario
    V->>C: empezar
    C->>T: menú de la portada
    T-->>C: categorías
    C->>T: primera página de cada categoría
    T-->>C: artículos y cuántas páginas hay
    par ocho pedidos a la vez
        C->>T: el resto de las páginas
        T-->>C: artículos
        C-)V: avance y artículos nuevos, por la cola
    end
    C->>T: mapa del sitio y fichas sin referencia
    T-->>C: lo que faltaba
    C->>C: PDF, planilla y comparación
    C-)V: listo, con el resultado
```

</details>

<details>
<summary><b>De dónde sale la referencia de un artículo</b></summary>

Casi siempre está en el listado. Si no, el programa abre la ficha de ese artículo y busca en cuatro lugares, del más confiable al menos:

1. El atributo `data-product`, donde el tema de PrestaShop deja el artículo entero en JSON.
2. El marcado de la ficha: `.product-reference` o `itemprop="sku"`.
3. Los datos estructurados para buscadores (`ld+json`).
4. Un texto que diga "Referencia:" o "REF.", como palabra suelta. En este rubro importa: `REF` también es el comienzo de **REF**LECTOR LED.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/limits-dark.svg"><img src="docs/img/icons/limits-light.svg" alt="" width="26" align="absmiddle"></picture> Límites

- Se probó contra la tienda de Electro Misiones y contra una inventada. Una tienda con un tema muy modificado puede necesitar cambios en `parsing.py`, y una que vive en una subcarpeta (`sitio.com/tienda`) no funciona.
- Excel separa las columnas solo si el sistema está en una región que usa `;`, como Argentina. En otras: *Datos → Desde texto/CSV*.
- El PDF se titula "Inventario Electro Misiones" con cualquier tienda.
- En Linux se probó con una pantalla virtual, no en una PC con escritorio.

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/questions-dark.svg"><img src="docs/img/icons/questions-light.svg" alt="" width="26" align="absmiddle"></picture> Preguntas

<details>
<summary><b>¿Sigue precios?</b></summary>

No. Toma la referencia, el nombre y la dirección de cada artículo, nunca precios ni stock. Para eso está [competitor-watch-api](https://github.com/wolkowyski/competitor-watch-api).

</details>

<details>
<summary><b>¿Carga a la tienda?</b></summary>

Hace ocho pedidos a la vez, como unas pocas personas navegando, y baja la velocidad cuando la tienda lo pide. El número se puede bajar en **Configuración**.

</details>

<details>
<summary><b>¿Lo puedo probar sin una tienda?</b></summary>

Sí. `tools/demo_store.py` es una tienda PrestaShop que corre en tu computadora, con 4.200 artículos que no existen. Tiene las mañas de una real, y se le puede pedir que falle:

```bash
python tools/demo_store.py                                                           # en una terminal
python inventario_electromisiones.py --url http://127.0.0.1:8100 --carpeta demo      # en otra
```

`--week 2` es la misma tienda unos días después, para ver los cambios. Con `--limit 20` responde `429` desde el pedido 21 de cada segundo.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/dev-dark.svg"><img src="docs/img/icons/dev-light.svg" alt="" width="26" align="absmiddle"></picture> Contribuir

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
ruff check . && ruff format --check .
```

Los tests levantan la tienda inventada y le hablan por HTTP de verdad: reintentos, límites, cortes, retomar y la ventana misma. Corren en Windows y en Linux con cada cambio, y la descarga también: se arma, se abre y se le pide un inventario entero.

<details>
<summary><b>Cómo está organizado el código</b></summary>

```text
inventario/
  parsing.py    lo que responde la tienda, convertido en datos. Sin red
  store.py      pedidos, reintentos y pausas
  catalog.py    los artículos: guardar, retomar y comparar
  export.py     PDF y planillas
  run.py        una corrida entera, etapa por etapa
  system.py     lo que Windows y Linux hacen a su manera
  cli.py        la consola
  ui/           la ventana: colores, íconos, esquema, instrumentos, tabla, vista previa y configuración
tests/          contra la tienda inventada
tools/          la tienda inventada, y lo que arma la descarga
```

Cada módulo conoce solo a los de arriba.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/license-dark.svg"><img src="docs/img/icons/license-light.svg" alt="" width="26" align="absmiddle"></picture> Licencia

[MIT](LICENSE) © Braian Leonel Wolkowyski

Las licencias de las bibliotecas que van dentro de la descarga están en `THIRD-PARTY.txt`, junto a ella en [Releases](https://github.com/wolkowyski/inventario-electromisiones/releases/latest).

<sub>Las imágenes muestran el programa real con una tienda inventada: sus artículos no existen. No está acelerado.</sub>
