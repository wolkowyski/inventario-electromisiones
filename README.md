<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/en/banner-dark.svg">
  <img src="docs/img/en/banner-light.svg" alt="Inventario Electro Misiones. An electrical diagram closes its four switches one by one: categories, listings, product pages and files. Meanwhile, a sheet fills up with articles." width="100%">
</picture>

**A Windows program that reads the whole catalogue of a PrestaShop store and turns it into a PDF to print, a spreadsheet and a list of what changed since last time.**

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/en/download-dark.svg"><img src="docs/img/en/download-light.svg" alt="Download for Windows" height="44"></picture></a>
<a href="#try-it-on-an-invented-store"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/en/try-dark.svg"><img src="docs/img/en/try-light.svg" alt="Try it on an invented store" height="44"></picture></a>

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest"><img src="https://img.shields.io/github/v/release/wolkowyski/inventario-electromisiones?style=flat-square&labelColor=17201F&color=FFCD00&label=version" alt="Latest version"></a>
<a href="https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/wolkowyski/inventario-electromisiones/tests.yml?branch=main&style=flat-square&labelColor=17201F&label=tests" alt="Tests"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-53605D?style=flat-square&labelColor=17201F" alt="MIT license"></a>
<img src="https://img.shields.io/badge/Python-3.11%2B-53605D?style=flat-square&labelColor=17201F&logo=python&logoColor=FFCD00" alt="Python 3.11 or later">
<img src="https://img.shields.io/badge/Tkinter-window-53605D?style=flat-square&labelColor=17201F&logo=python&logoColor=FFCD00" alt="Window made with Tkinter">
<img src="https://img.shields.io/badge/PrestaShop-store-53605D?style=flat-square&labelColor=17201F&logo=prestashop&logoColor=FFCD00" alt="Reads PrestaShop stores">

**English** | [Español](README.es.md)

[What it does](#what-you-can-do-with-it) &nbsp;|&nbsp; [When the store fails](#if-the-store-fails-nothing-is-lost) &nbsp;|&nbsp; [How it works](#how-it-works) &nbsp;|&nbsp; [Install](#install-and-use) &nbsp;|&nbsp; [Development](#development)

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/img/run-dark-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/img/run-light-still.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/run-dark.webp">
  <img src="docs/img/run-light.webp" alt="The window during a whole run: each switch of the diagram closes when its stage starts, the articles appear in the table and at the end the lamp turns on with 4,200 articles" width="100%">
</picture>

<sub>The real program. The store is invented and runs on the same computer: its 4,200 products do not exist. The interface is in Spanish because its users are in Argentina.</sub>

</div>

| <img src="docs/img/icons/store.svg" width="40" alt=""><br>It reads everything | <img src="docs/img/icons/pdf.svg" width="40" alt=""><br>It leaves files ready to use | <img src="docs/img/icons/changes.svg" width="40" alt=""><br>It remembers |
|---|---|---|
| Every category, every page of every listing, and the articles that no menu shows but the sitemap knows. | A PDF from A to Z, a spreadsheet that Excel opens with its accents, and both can be searched. | It compares with the previous run and says which articles came in, went out or changed. |

I made it for a real client: [Electro Misiones](https://www.electromisiones.com.ar), an electrical supplies shop in Argentina. Its online store has 308 categories in the menu, and one of them alone lists 4,047 articles (December 2026). The PDF puts that catalogue on paper, with the reference next to the name, and the comparison says what is different from last time.

It works for any store made with PrestaShop. It is not a price tracker: it takes the reference, the name and the address of each article, never prices or stock. For that there is [competitor-watch-api](https://github.com/wolkowyski/competitor-watch-api).

## What you can do with it

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/img/changes-dark-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/img/changes-light-still.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/changes-dark.webp">
  <img src="docs/img/changes-light.webp" alt="Typing lampara 12 calida leaves only the matching articles of 4,209. Then the Changes tab shows each article added, removed or modified, with what it said before" width="100%">
</picture>

| To | How |
|---|---|
| <img src="docs/img/icons/search.svg" width="28" align="top" alt="">&nbsp; **Find an article** | Search by any piece of the name or the reference. Accents, capitals and order do not matter: `lampara 12 calida` finds *Lámpara LED 12 W luz cálida E27*. |
| <img src="docs/img/icons/changes.svg" width="28" align="top" alt="">&nbsp; **See what changed** | One tab lists what came in, what went out and what changed, with what it said before. It is also saved as a spreadsheet. |
| <img src="docs/img/icons/saved.svg" width="28" align="top" alt="">&nbsp; **Start where you left off** | It opens with the last inventory of the folder, so you can search without reading the store again. |
| <img src="docs/img/icons/sheet.svg" width="28" align="top" alt="">&nbsp; **Take it to another program** | Select rows and paste them in Excel in their columns. A double click opens the article in the store. |
| <img src="docs/img/icons/clock.svg" width="28" align="top" alt="">&nbsp; **Let it run by itself** | The same `.exe` accepts arguments, so the Windows Task Scheduler can make the inventory every Monday. |
| <img src="docs/img/icons/moon.svg" width="28" align="top" alt="">&nbsp; **Work your way** | Light or dark, like Windows. Everything can be done with the keyboard, and the window fits in a laptop with the screen enlarged. |

### The PDF

<img src="docs/img/pdf.webp" alt="Two pages of the PDF: a table with the reference and the name of each article, and in the corner the first and last article of the page" width="100%">

Each page says in its corner which article it starts and ends with, like a dictionary. On screen, the side panel has an index by letter and each name opens the article in the store.

## If the store fails, nothing is lost

Reading hundreds of pages of somebody else's store means that some of them will fail. In the diagram, a stage that is cut opens its switch, as a circuit breaker does.

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="docs/img/cut-dark-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/img/cut-light-still.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/cut-dark.webp">
  <img src="docs/img/cut-light.webp" alt="The store starts to reject every request: the second switch opens in red and the program offers to resume. When it is resumed, it goes on from the pages that were missing and finishes" width="100%">
</picture>

| What happens | What the program does |
|---|---|
| The store asks for a break (`429`) | The whole program waits what the store says, two minutes at most, and goes on. |
| A page fails (`5xx`, a cut connection) | It tries up to four times, each time waiting longer. |
| The store goes down or blocks it (`403`) | After ten failures in a row it stops, saves what it read and does not touch the previous files. |
| Only a few pages fail | It finishes and says so. The missing articles are **not** reported as removed, because nobody knows. |
| You cancel or close the window | It stops at once and saves. The next run asks only for the pages that were missing. |
| The PDF is open in another program | It says so before it starts, not after reading the whole store. |
| An article has no reference | It appears as `S/REF`. The program does not make one up. |

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/en/flow-dark.svg">
  <img src="docs/img/en/flow-light.svg" alt="The four stages. Categories reads the menu of the home page. Listings reads every page, as JSON or HTML, and gets names, references and addresses. Product pages reads the sitemap and the pages it needs to complete the rest. Files sorts everything and leaves a PDF, a spreadsheet, what changed and the saved inventory, against which the next run compares." width="100%">
</picture>

The window never waits for the network. The run lives in another thread and says how it is going through a queue. The console prints that same queue.

```mermaid
sequenceDiagram
    actor P as Person
    participant W as Window
    participant R as Run (another thread)
    participant S as Store
    P->>W: Actualizar inventario
    W->>R: start
    R->>S: menu of the home page
    S-->>R: categories
    R->>S: first page of each category
    S-->>R: articles and how many pages there are
    par eight requests at a time
        R->>S: the rest of the pages
        S-->>R: articles
        R-)W: progress and new articles, by the queue
    end
    R->>S: sitemap and the pages without a reference
    S-->>R: what was missing
    R->>R: PDF, spreadsheet and comparison
    R-)W: done, with the result
```

<details>
<summary><b>Where the reference of an article comes from</b></summary>

Usually it is in the listing. If it is not, the program opens the page of that article and looks in four places, from the most reliable to the least:

1. The `data-product` attribute, where the PrestaShop theme leaves the whole article as JSON.
2. The marking of the page: `.product-reference` or `itemprop="sku"`.
3. The structured data for search engines (`ld+json`).
4. A text that says "Referencia:" or "REF.", as a word on its own. This matters in this trade: a search for just `REF` read "**REF**LECTOR LED" as the reference "LECTOR".

</details>

<details>
<summary><b>Why it asks for pages and not for categories</b></summary>

Version 1.1 gave one category to each thread. In a store where one category has 113 pages and the rest have three, a single thread ended up reading 113 pages in a row while the other seven had nothing to do. Now the first page of each category says how many there are, and the unit of work is the page. It makes the same number of requests at a time, eight by default, but nobody is left idle.

</details>

## From 1.1 to 2.0: 37% less time and no false removals

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/en/measured-dark.svg">
  <img src="docs/img/en/measured-light.svg" alt="Version 1.1 against version 2.0. Reading the whole store: 53.8 against 33.9 seconds. Processor time: 10.6 against 6.7 seconds. Memory at its peak: 162 against 109 MB. Opening the program: 2.1 against 0.7 seconds. Cancelling during a wait: 58 against 0.1 seconds." width="100%">
</picture>

<details>
<summary><b>How it was measured</b></summary>

Both versions read the same invented store on the same computer, three times each. The chart shows the median.

- The store has 4,200 articles in 300 categories. Its answers weigh hundreds of KB, like those of the real store, and each one takes 300 ms.
- Both versions make eight requests at a time.
- Opening the program is the time from starting the published `.exe` until its window appears.
- The last row is a run cancelled while the store asks for a 20-second break. Version 1.1 finished all its waits before it stopped.

</details>

Version 1.1 also had these errors. Each one has a test now:

| In 1.1 | In 2.0 |
|---|---|
| A store that blocked it halfway produced 808 false removals out of 1,192 articles, and the next run 808 false additions | It stops and keeps the previous inventory |
| The sitemaps of the official PrestaShop module were read as empty, so the articles outside the menu were missing: 27 of 4,200 | They are read |
| From the console, the second run never found anything removed or modified | It compares against the last finished run |
| A spreadsheet open in Excel made the whole reading fail at the end | It is checked at the beginning |

## Install and use

It needs Windows 10 or 11 of 64 bits.

1. Download `InventarioElectroMisiones.exe` from the [latest version](https://github.com/wolkowyski/inventario-electromisiones/releases/latest). It is a single file, without an installer.
2. Open it. It is not signed, so Windows may show a warning the first time: *More info*, *Run anyway*. The version page has its SHA-256 to check that it is the original.
3. Choose the folder and press **Generar inventario**.

The store and how many requests to make at a time are in **Configuración**.

| It leaves in the folder | What it has |
|---|---|
| <img src="docs/img/icons/pdf.svg" width="24" align="top" alt="">&nbsp; **PDF** | Reference and name, from A to Z<br>`inventario_electromisiones.pdf` |
| <img src="docs/img/icons/sheet.svg" width="24" align="top" alt="">&nbsp; **Spreadsheet** | Reference, name and address, separated by `;`<br>`inventario_electromisiones.csv` |
| <img src="docs/img/icons/changes.svg" width="24" align="top" alt="">&nbsp; **Changes** | From the second run on: each addition, removal and change, with what it said before<br>`cambios_inventario.csv` |
| <img src="docs/img/icons/saved.svg" width="24" align="top" alt="">&nbsp; **Saved inventory** | What the next run compares against<br>`inventario_anterior.json` |

### From the console

With Python 3.11 or later. The commands are the same in PowerShell and in Bash:

```bash
python -m pip install -r requirements.txt
python inventario_gui.py                                       # the window
python inventario_electromisiones.py --probar                  # one page and three articles, writes nothing
python inventario_electromisiones.py --carpeta salida          # a whole run
```

| Option | What for |
|---|---|
| `--carpeta` | Where to leave the files. By default, the current folder |
| `--url` | Another PrestaShop store |
| `--workers` | How many requests at a time, 8 by default. Lower it if the store answers `429` or `403` |
| `--reiniciar` | Do not resume the run that was left unfinished |
| `--probar` | Check that the store can be read, without writing anything |

It ends with code 0 if it finished, 1 if it could not and 130 if it was cancelled.

<details>
<summary><b>An inventory every Monday, by itself</b></summary>

With arguments, the `.exe` works without a window. In PowerShell, with your own paths:

```powershell
$run = New-ScheduledTaskAction -Execute "C:\Programas\InventarioElectroMisiones.exe" -Argument '--carpeta "D:\Inventario" --reiniciar'
$when = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8am
Register-ScheduledTask -TaskName "Inventario semanal" -Action $run -Trigger $when
```

Next time you open the program with that folder, the result is there.

</details>

### Try it on an invented store

`tools/demo_store.py` is a PrestaShop store that runs on your computer, with 4,200 products that do not exist. Everything on this page was recorded with it. It has the same quirks as a real one, and it can be asked to fail:

```bash
python tools/demo_store.py                    # in one terminal
python inventario_electromisiones.py --url http://127.0.0.1:8100 --carpeta demo      # in another
```

`--week 2` is the same store some days later, to see the changes. `--limit 20` makes it answer `429` from the 21st request of each second.

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
ruff check . && ruff format --check .
```

The 60 tests start the invented store and talk to it over real HTTP: retries, limits, cuts, resuming, files of version 1.1 and the window itself. They run on Windows and Linux, with Python 3.11 and 3.14. GitHub Actions builds the `.exe` on every pull request, opens it and makes a whole inventory with it.

```text
inventario/
  parsing.py    what the store answers, turned into data. No network
  store.py      requests, retries and pauses
  catalog.py    the products: saving, resuming and comparing
  export.py     PDF and spreadsheets
  run.py        a whole run, stage by stage
  cli.py        the console
  ui/           the window: colors, icons, diagram, table and settings
tests/          against the invented store
tools/          the invented store
```

Each module only knows the ones above it. `inventario_gui.py` and `inventario_electromisiones.py` are the two commands.

<details>
<summary><b>Build the .exe</b></summary>

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconsole --onefile --icon assets/icon.ico --name InventarioElectroMisiones inventario_gui.py
```

</details>

## Limits

- It was tested against the store of Electro Misiones and against the invented one. A store with a very modified theme may need changes in `parsing.py`, and one that lives in a subfolder (`site.com/store`) does not work.
- Excel separates the columns of the spreadsheet by itself if Windows is set to a region that uses `;`, like Argentina. In others: *Data*, *From Text/CSV*.
- The PDF is titled "Inventario Electro Misiones" with any store.

## Author and license

Made by [Braian Leonel Wolkowyski](https://github.com/wolkowyski). [MIT](LICENSE) license.
