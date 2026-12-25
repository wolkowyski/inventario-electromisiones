<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/es/banner-dark.svg">
  <img src="docs/img/es/banner-light.svg" alt="Inventario Electro Misiones. Un esquema eléctrico cierra sus cuatro llaves de a una: categorías, listados, fichas y archivos. Mientras tanto, una hoja se llena de artículos." width="100%">
</picture>

**Un programa para Windows que lee el catálogo entero de una tienda PrestaShop y lo convierte en un PDF para imprimir, una planilla y una lista de lo que cambió desde la última vez.**

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/es/download-dark.svg"><img src="docs/img/es/download-light.svg" alt="Descargar para Windows" height="44"></picture></a>
<a href="#probarlo-con-una-tienda-inventada"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/es/try-dark.svg"><img src="docs/img/es/try-light.svg" alt="Probarlo con una tienda inventada" height="44"></picture></a>

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest"><img src="https://img.shields.io/github/v/release/wolkowyski/inventario-electromisiones?style=flat-square&labelColor=17201F&color=FFCD00&label=versi%C3%B3n" alt="Última versión"></a>
<a href="https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/wolkowyski/inventario-electromisiones/tests.yml?branch=main&style=flat-square&labelColor=17201F&label=pruebas" alt="Pruebas"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-53605D?style=flat-square&labelColor=17201F" alt="Licencia MIT"></a>
<img src="https://img.shields.io/badge/Python-3.11%2B-53605D?style=flat-square&labelColor=17201F&logo=python&logoColor=FFCD00" alt="Python 3.11 o posterior">
<img src="https://img.shields.io/badge/Tkinter-ventana-53605D?style=flat-square&labelColor=17201F&logo=python&logoColor=FFCD00" alt="Ventana hecha con Tkinter">
<img src="https://img.shields.io/badge/PrestaShop-tienda-53605D?style=flat-square&labelColor=17201F&logo=prestashop&logoColor=FFCD00" alt="Lee tiendas PrestaShop">

[English](README.md) | **Español**

[Qué hace](#qué-podés-hacer) &nbsp;|&nbsp; [Cuando la tienda falla](#si-la-tienda-falla-no-se-pierde-nada) &nbsp;|&nbsp; [Cómo funciona](#cómo-funciona) &nbsp;|&nbsp; [Instalación](#instalarlo-y-usarlo) &nbsp;|&nbsp; [Desarrollo](#desarrollo)

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/img/run-dark-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/img/run-light-still.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/run-dark.webp">
  <img src="docs/img/run-light.webp" alt="La ventana durante una corrida entera: cada llave del esquema se cierra cuando empieza su etapa, los artículos van apareciendo en la tabla y al final se prende la lámpara con 4.200 artículos" width="100%">
</picture>

<sub>El programa real. La tienda es inventada y corre en la misma computadora: sus 4.200 productos no existen.</sub>

</div>

| <img src="docs/img/icons/store.svg" width="40" alt=""><br>Lee todo | <img src="docs/img/icons/pdf.svg" width="40" alt=""><br>Deja archivos listos para usar | <img src="docs/img/icons/changes.svg" width="40" alt=""><br>Se acuerda |
|---|---|---|
| Todas las categorías, todas las páginas de cada listado y los artículos que ningún menú muestra pero el mapa del sitio conoce. | Un PDF de la A a la Z y una planilla que Excel abre con sus tildes. En los dos se puede buscar. | Compara con la corrida anterior y dice qué artículos entraron, salieron o cambiaron. |

Lo hice para un cliente real: [Electro Misiones](https://www.electromisiones.com.ar), una casa de materiales eléctricos. Su tienda tiene 308 categorías en el menú, y una sola lista 4.047 artículos (diciembre de 2026). El PDF pone ese catálogo en papel, con la referencia al lado del nombre, y la comparación dice qué cambió desde la última vez.

Sirve para cualquier tienda hecha con PrestaShop. No sigue precios: toma la referencia, el nombre y la dirección de cada artículo, nunca precios ni stock. Para eso está [competitor-watch-api](https://github.com/wolkowyski/competitor-watch-api).

## Qué podés hacer

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/img/changes-dark-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/img/changes-light-still.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/changes-dark.webp">
  <img src="docs/img/changes-light.webp" alt="Al escribir lampara 12 calida quedan solo los artículos que coinciden, de 4.209. Después, la pestaña Cambios muestra cada alta, baja y modificación, con lo que decía antes" width="100%">
</picture>

| Para | Cómo |
|---|---|
| <img src="docs/img/icons/search.svg" width="28" align="top" alt="">&nbsp; **Encontrar un artículo** | Buscá por cualquier parte del nombre o de la referencia. No importan las tildes, las mayúsculas ni el orden: `lampara 12 calida` encuentra *Lámpara LED 12 W luz cálida E27*. |
| <img src="docs/img/icons/changes.svg" width="28" align="top" alt="">&nbsp; **Ver qué cambió** | Una pestaña muestra lo que entró, lo que salió y lo que cambió, con lo que decía antes. También queda en una planilla. |
| <img src="docs/img/icons/saved.svg" width="28" align="top" alt="">&nbsp; **Seguir donde estabas** | Se abre con el último inventario de la carpeta: podés buscar sin volver a leer la tienda. |
| <img src="docs/img/icons/sheet.svg" width="28" align="top" alt="">&nbsp; **Llevarlo a otro programa** | Elegí filas y pegalas en Excel, cada dato en su columna. Con doble clic se abre el artículo en la tienda. |
| <img src="docs/img/icons/clock.svg" width="28" align="top" alt="">&nbsp; **Dejarlo solo** | El mismo `.exe` acepta argumentos: el Programador de tareas de Windows puede hacer el inventario todos los lunes. |
| <img src="docs/img/icons/moon.svg" width="28" align="top" alt="">&nbsp; **Usarlo a tu manera** | Claro u oscuro, como esté Windows. Todo se puede hacer con el teclado, y la ventana entra en una notebook con la pantalla agrandada. |

### El PDF

<img src="docs/img/pdf.webp" alt="Dos páginas del PDF: una tabla con la referencia y el nombre de cada artículo, y en la esquina el primero y el último de la página" width="100%">

Cada página dice en su esquina con qué artículo empieza y con cuál termina, como un diccionario. En pantalla, el panel lateral tiene un índice por letra y cada nombre abre el artículo en la tienda.

## Si la tienda falla, no se pierde nada

Leer cientos de páginas de una tienda ajena quiere decir que alguna va a fallar. En el esquema, la etapa que se corta abre su llave, como hace una térmica.

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/img/cut-dark-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/img/cut-light-still.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/cut-dark.webp">
  <img src="docs/img/cut-light.webp" alt="La tienda empieza a rechazar todos los pedidos: la segunda llave se abre en rojo y el programa ofrece retomar. Al retomar sigue por las páginas que faltaban y termina" width="100%">
</picture>

| Qué pasa | Qué hace el programa |
|---|---|
| La tienda pide una pausa (`429`) | Espera todo el programa lo que la tienda diga, dos minutos como mucho, y sigue. |
| Falla una página (`5xx`, conexión cortada) | Prueba hasta cuatro veces, y cada vez espera más. |
| La tienda se cae o lo bloquea (`403`) | Después de diez fallos seguidos se detiene, guarda lo leído y no toca los archivos anteriores. |
| Fallan solo algunas páginas | Termina y lo dice. Los artículos que faltan **no** se informan como bajas, porque no se sabe. |
| Cancelás o cerrás la ventana | Para en el momento y guarda. La próxima corrida pide solo las páginas que faltaban. |
| El PDF está abierto en otro programa | Lo avisa antes de empezar, no después de leer toda la tienda. |
| Un artículo no tiene referencia | Sale como `S/REF`. El programa no inventa una. |

## Cómo funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/es/flow-dark.svg">
  <img src="docs/img/es/flow-light.svg" alt="Las cuatro etapas. Categorías lee el menú de la portada. Listados lee cada página, en JSON o en HTML, y obtiene nombres, referencias y direcciones. Fichas lee el mapa del sitio y las fichas que faltan para completar el resto. Archivos ordena todo y deja un PDF, una planilla, qué cambió y el inventario guardado, contra el que compara la próxima corrida." width="100%">
</picture>

La ventana nunca espera a la red. La corrida vive en otro hilo y cuenta cómo va por una cola. La consola imprime esa misma cola.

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

<details>
<summary><b>De dónde sale la referencia de un artículo</b></summary>

Casi siempre está en el listado. Si no, el programa abre la ficha de ese artículo y busca en cuatro lugares, del más confiable al menos:

1. El atributo `data-product`, donde el tema de PrestaShop deja el artículo entero en JSON.
2. El marcado de la ficha: `.product-reference` o `itemprop="sku"`.
3. Los datos estructurados para buscadores (`ld+json`).
4. Un texto que diga "Referencia:" o "REF.", como palabra suelta. En este rubro importa: buscar solo `REF` leía "**REF**LECTOR LED" como la referencia "LECTOR".

</details>

<details>
<summary><b>Por qué pide páginas y no categorías</b></summary>

La versión 1.1 le daba una categoría a cada hilo. En una tienda donde una categoría tiene 113 páginas y las demás tienen tres, un solo hilo terminaba leyendo 113 páginas en fila mientras los otros siete no tenían nada que hacer. Ahora la primera página de cada categoría dice cuántas hay, y la unidad de trabajo es la página. Hace la misma cantidad de pedidos a la vez, ocho si no se cambia, pero ninguno queda de brazos cruzados.

</details>

## De la 1.1 a la 2.0: 37 % menos de tiempo y ninguna baja falsa

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/es/measured-dark.svg">
  <img src="docs/img/es/measured-light.svg" alt="La versión 1.1 contra la 2.0. Leer la tienda entera: 53,8 contra 33,9 segundos. Tiempo de procesador: 10,6 contra 6,7 segundos. Memoria máxima: 162 contra 109 MB. Abrir el programa: 2,1 contra 0,7 segundos. Cancelar durante una espera: 58 contra 0,1 segundos." width="100%">
</picture>

<details>
<summary><b>Cómo se midió</b></summary>

Las dos versiones leyeron la misma tienda inventada en la misma computadora, tres veces cada una. El gráfico muestra la mediana.

- La tienda tiene 4.200 artículos en 300 categorías. Sus respuestas pesan cientos de KB, como las de la tienda real, y cada una tarda 300 ms.
- Las dos versiones hacen ocho pedidos a la vez.
- Abrir el programa es el tiempo desde que se inicia el `.exe` publicado hasta que aparece la ventana.
- La última fila es una corrida cancelada mientras la tienda pide una pausa de 20 segundos. La versión 1.1 cumplía todas las esperas antes de parar.

</details>

La versión 1.1 también tenía estos errores. Ahora cada uno tiene su prueba:

| En la 1.1 | En la 2.0 |
|---|---|
| Una tienda que lo bloqueaba a la mitad producía 808 bajas falsas sobre 1.192 artículos, y la corrida siguiente, 808 altas falsas | Se detiene y conserva el inventario anterior |
| El mapa del sitio que genera el módulo oficial de PrestaShop se leía vacío, y faltaban los artículos que no están en el menú: 27 de 4.200 | Se lee |
| Desde la consola, la segunda corrida nunca encontraba bajas ni modificaciones | Compara contra la última corrida terminada |
| Una planilla abierta en Excel hacía fallar toda la lectura al final | Se comprueba al principio |

## Instalarlo y usarlo

Hace falta Windows 10 u 11 de 64 bits.

1. Descargá `InventarioElectroMisiones.exe` de la [última versión](https://github.com/wolkowyski/inventario-electromisiones/releases/latest). Es un solo archivo, sin instalador.
2. Abrilo. No está firmado, así que Windows puede mostrar un aviso la primera vez: *Más información*, *Ejecutar de todas formas*. En la página de la versión está su SHA-256, para comprobar que es el original.
3. Elegí la carpeta y tocá **Generar inventario**.

La tienda y la cantidad de pedidos a la vez se cambian en **Configuración**.

| Deja en la carpeta | Qué tiene |
|---|---|
| <img src="docs/img/icons/pdf.svg" width="24" align="top" alt="">&nbsp; **PDF** | Referencia y nombre, de la A a la Z<br>`inventario_electromisiones.pdf` |
| <img src="docs/img/icons/sheet.svg" width="24" align="top" alt="">&nbsp; **Planilla** | Referencia, nombre y dirección, separados por `;`<br>`inventario_electromisiones.csv` |
| <img src="docs/img/icons/changes.svg" width="24" align="top" alt="">&nbsp; **Cambios** | Desde la segunda corrida: cada alta, baja y modificación, con lo que decía antes<br>`cambios_inventario.csv` |
| <img src="docs/img/icons/saved.svg" width="24" align="top" alt="">&nbsp; **Inventario guardado** | Contra lo que compara la próxima corrida<br>`inventario_anterior.json` |

### Desde la consola

Con Python 3.11 o posterior. Los comandos son iguales en PowerShell y en Bash:

```bash
python -m pip install -r requirements.txt
python inventario_gui.py                                       # la ventana
python inventario_electromisiones.py --probar                  # una página y tres artículos, no escribe nada
python inventario_electromisiones.py --carpeta salida          # una corrida entera
```

| Opción | Para qué |
|---|---|
| `--carpeta` | Dónde dejar los archivos. Si no se dice, la carpeta actual |
| `--url` | Otra tienda PrestaShop |
| `--workers` | Cuántos pedidos a la vez, 8 si no se dice. Bajalo si la tienda responde `429` o `403` |
| `--reiniciar` | No retomar la corrida que quedó sin terminar |
| `--probar` | Comprobar que la tienda se puede leer, sin escribir nada |

Termina con código 0 si llegó al final, 1 si no pudo y 130 si se canceló.

<details>
<summary><b>Un inventario todos los lunes, solo</b></summary>

Con argumentos, el `.exe` trabaja sin ventana. En PowerShell, con tus rutas:

```powershell
$run = New-ScheduledTaskAction -Execute "C:\Programas\InventarioElectroMisiones.exe" -Argument '--carpeta "D:\Inventario" --reiniciar'
$when = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8am
Register-ScheduledTask -TaskName "Inventario semanal" -Action $run -Trigger $when
```

La próxima vez que abras el programa con esa carpeta, el resultado está ahí.

</details>

### Probarlo con una tienda inventada

`tools/demo_store.py` es una tienda PrestaShop que corre en tu computadora, con 4.200 productos que no existen. Todo lo que se ve en esta página se grabó con ella. Tiene las mismas mañas que una real, y se le puede pedir que falle:

```bash
python tools/demo_store.py                    # en una terminal
python inventario_electromisiones.py --url http://127.0.0.1:8100 --carpeta demo      # en otra
```

`--week 2` es la misma tienda unos días después, para ver los cambios. `--limit 20` hace que responda `429` desde el pedido 21 de cada segundo.

## Desarrollo

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
ruff check . && ruff format --check .
```

Las 59 pruebas levantan la tienda inventada y le hablan por HTTP de verdad: reintentos, límites, cortes, corridas retomadas, archivos de la versión 1.1 y la ventana misma. Corren en Windows y en Linux, con Python 3.11 y 3.14. GitHub Actions compila el `.exe` en cada pull request, lo abre y hace un inventario entero con él.

```text
inventario/
  parsing.py    lo que responde la tienda, convertido en datos. Sin red
  store.py      pedidos, reintentos y pausas
  catalog.py    los productos: guardar, retomar y comparar
  export.py     PDF y planillas
  run.py        una corrida entera, etapa por etapa
  cli.py        la consola
  ui/           la ventana: colores, íconos, esquema, tabla y configuración
tests/          contra la tienda inventada
tools/          la tienda inventada
```

Cada módulo conoce solo a los de arriba. `inventario_gui.py` e `inventario_electromisiones.py` son los dos comandos.

<details>
<summary><b>Compilar el .exe</b></summary>

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconsole --onefile --icon assets/icon.ico --name InventarioElectroMisiones inventario_gui.py
```

</details>

## Límites

- Se probó contra la tienda de Electro Misiones y contra la inventada. Una tienda con el tema muy modificado puede necesitar cambios en `parsing.py`, y una que viva en una subcarpeta (`sitio.com/tienda`) no funciona.
- Excel separa solo las columnas de la planilla si Windows está en una región que usa `;`, como Argentina. En otras: *Datos*, *De texto/CSV*.
- El PDF se titula "Inventario Electro Misiones" con cualquier tienda.

## Autor y licencia

Hecho por [Braian Leonel Wolkowyski](https://github.com/wolkowyski). Licencia [MIT](LICENSE).
