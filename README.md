<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/logo-dark.svg"><img src="docs/img/logo-light.svg" alt="Inventario Electro Misiones" width="380"></picture>

# Inventario Electro Misiones

**The whole catalogue of an online store, on paper and in a spreadsheet.**

It reads every article of a PrestaShop store and leaves a PDF from A to Z and a file for Excel.<br>Each time, it also says what came in, what went out and what changed since the last one.

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/InventarioElectroMisiones.exe"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/en/download-windows-dark.svg"><img src="docs/img/en/download-windows-light.svg" alt="Download for Windows" height="46"></picture></a>
<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/inventario-electromisiones-linux-x64.tar.gz"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/en/download-linux-dark.svg"><img src="docs/img/en/download-linux-light.svg" alt="Download for Linux" height="46"></picture></a>

<a href="https://github.com/wolkowyski/inventario-electromisiones/releases/latest"><img src="https://img.shields.io/github/v/release/wolkowyski/inventario-electromisiones?style=flat-square&color=2f81f7&label=version" alt="version"></a>
<a href="https://github.com/wolkowyski/inventario-electromisiones/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/wolkowyski/inventario-electromisiones/tests.yml?branch=main&style=flat-square&label=tests" alt="tests"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-6e7681?style=flat-square" alt="license: MIT"></a>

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

**English** · [Español](README.es.md)

[The problem](#-the-problem) &nbsp;·&nbsp;
[What it does](#-what-it-does) &nbsp;·&nbsp;
[Installation](#-installation) &nbsp;·&nbsp;
[Features](#-features) &nbsp;·&nbsp;
[Command line](#-command-line) &nbsp;·&nbsp;
[How it works](#-how-it-works) &nbsp;·&nbsp;
[Limits](#-limits) &nbsp;·&nbsp;
[Questions](#-questions)

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/run-phone-dark.webp">
  <source media="(max-width: 600px)" srcset="docs/img/run-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/run-dark.webp">
  <img src="docs/img/run-light.webp" alt="A whole run: the numbers climb, each switch closes when its stage starts, the PDF and the table fill up and at the end the lamp turns on" width="100%">
</picture>

<sub>A store with 4,200 articles, from start to finish. The interface is in Spanish.</sub>

</div>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/problem-dark.svg"><img src="docs/img/icons/problem-light.svg" alt="" width="26" align="absmiddle"></picture> The problem

| <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/folder-dark.svg"><img src="docs/img/icons/folder-light.svg" alt="" width="36" align="absmiddle"></picture><br>The catalogue is only on the web | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/branch-dark.svg"><img src="docs/img/icons/branch-light.svg" alt="" width="36" align="absmiddle"></picture><br>Nobody notices what changes | <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/speed-dark.svg"><img src="docs/img/icons/speed-light.svg" alt="" width="36" align="absmiddle"></picture><br>It is too big to copy by hand |
|:---:|:---:|:---:|
| Whoever attends the counter or takes an order by phone wants a list to go through, not thousands of pages to click. | Articles come in, go out and change their reference, and the store does not say which ones. | The store of this client has 308 categories in its menu, and a single one lists 4,047 articles. |

I made it for a real client: [Electro Misiones](https://www.electromisiones.com.ar), an electrical supplies shop in Argentina. It works with any store made with PrestaShop.

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/what-dark.svg"><img src="docs/img/icons/what-light.svg" alt="" width="26" align="absmiddle"></picture> What it does

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/en/flow-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/img/en/flow-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/en/flow-dark.svg">
  <img src="docs/img/en/flow-light.svg" alt="The four stages: what each one reads from the store and what it gets, and the four files that stay in the folder" width="100%">
</picture>

You choose a folder and press one button. It goes through the menu of the store, every page of every category and the sitemap, so it also finds the articles that no menu shows. The diagram in the window is the one of an electrical panel: each stage is a switch, and the lamp turns on when the inventory is ready.

Above the diagram, four instruments say how many articles there are so far, how many pages per second it reads, how long it has been going and whether any page failed. Below it, a bar fills with the whole run.

| It leaves in the folder | What it has |
|---|---|
| **PDF** | Reference and name of each article, from A to Z<br>`inventario_electromisiones.pdf` |
| **Spreadsheet** | Reference, name and address, for Excel<br>`inventario_electromisiones.csv` |
| **Changes** | From the second time on: each addition, removal and change<br>`cambios_inventario.csv` |
| **Saved inventory** | What the next run compares against<br>`inventario_anterior.json` |

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/install-dark.svg"><img src="docs/img/icons/install-light.svg" alt="" width="26" align="absmiddle"></picture> Installation

<details open>
<summary><b>Windows 10 and 11</b></summary>

Download [InventarioElectroMisiones.exe](https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/InventarioElectroMisiones.exe) and open it. It is a single file, without an installer, and you do not need Python.

It is not signed, so the first time Windows may show a warning: choose *More info → Run anyway*. The SHA-256 sum of each file is in [Releases](https://github.com/wolkowyski/inventario-electromisiones/releases/latest).

</details>

<details>
<summary><b>Linux</b></summary>

You do not need Python.

```bash
curl -LO https://github.com/wolkowyski/inventario-electromisiones/releases/latest/download/inventario-electromisiones-linux-x64.tar.gz
tar xzf inventario-electromisiones-linux-x64.tar.gz
./inventario-electromisiones-linux-x64/inventario-electromisiones
```

It is for 64-bit PCs with a desktop and glibc 2.35 or newer. Every change opens it on Ubuntu 22.04 and Debian 12.

</details>

<details>
<summary><b>From the source code</b></summary>

```bash
git clone https://github.com/wolkowyski/inventario-electromisiones.git
cd inventario-electromisiones
python -m pip install -r requirements.txt
python inventario_gui.py
```

It needs Python 3.11 or newer with Tkinter. On Debian and Ubuntu that is the package `python3-tk`.

</details>

The first time, choose where to leave the files and press **Generar inventario**. The store and how many requests to make at a time are in **Configuración**.

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/features-dark.svg"><img src="docs/img/icons/features-light.svg" alt="" width="26" align="absmiddle"></picture> Features

### Where is that lamp, and what changed?

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/changes-phone-dark.webp">
  <source media="(max-width: 600px)" srcset="docs/img/changes-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/changes-dark.webp">
  <img src="docs/img/changes-light.webp" alt="Typing lampara 12 calida leaves only the articles that match. Then the Changes tab shows each addition, removal and change" width="100%">
</picture>

Search by any piece of the name or the reference. Accents, capitals and order do not matter: `lampara 12 calida` finds *Lámpara LED 12 W luz cálida E27*. A double click opens the article in the store, and the rows you copy land in Excel in their columns.

**Cambios** lists what came in, what went out and what changed since the previous inventory, with what it said before. It is also saved as a spreadsheet, to send it to whoever updates the prices or the shelves.

### Can I print it?

<picture>
  <source media="(max-width: 600px)" srcset="docs/img/pdf-phone.webp">
  <img src="docs/img/pdf.webp" alt="Two pages of the PDF, a grid with the reference and the name of each article and how many there are in the title" width="100%">
</picture>

The PDF is made for paper. Each page says in its corner which article it starts and ends with, like a dictionary, so you find a page without reading it. On screen, the side panel has an index by letter and each name opens the article in the store.

You do not have to open it to know how it is coming out. The **Vista previa del PDF** tab shows it while the store is read, row by row, then each page as it is written, and at the end the whole thing, to go through it or search in it.

### What if the store fails halfway?

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/img/cut-phone-dark.webp">
  <source media="(max-width: 600px)" srcset="docs/img/cut-phone-light.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/cut-dark.webp">
  <img src="docs/img/cut-light.webp" alt="The store starts to reject every request: the second switch opens in red. When it is resumed, it goes on from the pages that were missing" width="100%">
</picture>

Reading hundreds of pages of somebody else's store means that some will fail. The stage that is cut opens its switch, as a circuit breaker does, and what was read is saved. Next time it asks only for what was missing.

<details>
<summary><b>What it does in each case</b></summary>

| What happens | What the program does |
|---|---|
| The store asks for a break (`429`) | The whole program waits what the store says, two minutes at most, and goes on. |
| A page fails (`5xx`, a cut connection) | It tries up to four times, each time waiting longer. |
| The store goes down or blocks it (`403`) | After ten failures in a row it stops, saves what it read and does not touch the previous files. |
| Only a few pages fail | It finishes and says so. The missing articles are **not** reported as removed, because nobody knows. |
| You cancel or close the window | It stops at once and saves. |
| The PDF is open in another program | It says so before it starts, not after reading the whole store. |
| An article has no reference | It appears as `S/REF`. The program does not make one up. |

</details>

### And also

<table><tr><td><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/folder-dark.svg"><img src="docs/img/icons/folder-light.svg" alt="" width="22" align="absmiddle"></picture> &nbsp;<b>It&nbsp;remembers</b></td><td>It opens with the last inventory of the folder, so you can search without reading the store again.</td></tr><tr><td><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/activity-dark.svg"><img src="docs/img/icons/activity-light.svg" alt="" width="22" align="absmiddle"></picture> &nbsp;<b>By&nbsp;itself</b></td><td>The same program works without a window, for an inventory every Monday.</td></tr><tr><td><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/themes-dark.svg"><img src="docs/img/icons/themes-light.svg" alt="" width="22" align="absmiddle"></picture> &nbsp;<b>Light&nbsp;or&nbsp;dark</b></td><td>Like your system, or the one you choose, also in the middle of a run. Everything can be done with the keyboard.</td></tr></table>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/terminal-dark.svg"><img src="docs/img/icons/terminal-light.svg" alt="" width="26" align="absmiddle"></picture> Command line

With arguments it works without a window. From the code, the command is `python inventario_electromisiones.py`; from the download, the program itself.

```bash
python inventario_electromisiones.py --probar             # one page and three articles, writes nothing
python inventario_electromisiones.py --carpeta salida     # a whole run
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

On Windows, in PowerShell, with your own paths:

```powershell
$run = New-ScheduledTaskAction -Execute "C:\Programas\InventarioElectroMisiones.exe" -Argument '--carpeta "D:\Inventario" --reiniciar'
$when = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8am
Register-ScheduledTask -TaskName "Inventario semanal" -Action $run -Trigger $when
```

On Linux, a line in `crontab -e`:

```text
0 8 * * 1  ~/inventario-electromisiones-linux-x64/inventario-electromisiones --carpeta ~/Inventario --reiniciar
```

Next time you open the program with that folder, the result is there.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/how-dark.svg"><img src="docs/img/icons/how-light.svg" alt="" width="26" align="absmiddle"></picture> How it works

The first page of each category says how many there are, and from then on the program asks for eight pages at a time, from any category. A single category can have 113 pages: sharing out pages, and not categories, keeps the eight busy until the end. With 4,200 articles and a store that takes 0.3 seconds to answer, it takes 34 seconds.

The window never waits for the network. The run lives in another thread and says how it is going through a queue, which the console prints and the window draws.

<details>
<summary><b>The conversation with the store, step by step</b></summary>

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

</details>

<details>
<summary><b>Where the reference of an article comes from</b></summary>

Usually it is in the listing. If it is not, the program opens the page of that article and looks in four places, from the most reliable to the least:

1. The `data-product` attribute, where the PrestaShop theme leaves the whole article as JSON.
2. The marking of the page: `.product-reference` or `itemprop="sku"`.
3. The structured data for search engines (`ld+json`).
4. A text that says "Referencia:" or "REF.", as a word on its own. In this trade it matters: `REF` is also the start of **REF**LECTOR LED.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/limits-dark.svg"><img src="docs/img/icons/limits-light.svg" alt="" width="26" align="absmiddle"></picture> Limits

- It was tested against the store of Electro Misiones and against an invented one. A store with a very modified theme may need changes in `parsing.py`, and one that lives in a subfolder (`site.com/store`) does not work.
- Excel separates the columns by itself if the system is set to a region that uses `;`, like Argentina. In others: *Data → From Text/CSV*.
- The PDF is titled "Inventario Electro Misiones" with any store.
- On Linux it was tried on a virtual screen, not on a PC with a desktop.

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/questions-dark.svg"><img src="docs/img/icons/questions-light.svg" alt="" width="26" align="absmiddle"></picture> Questions

<details>
<summary><b>Does it follow prices?</b></summary>

No. It takes the reference, the name and the address of each article, never prices or stock. For that there is [competitor-watch-api](https://github.com/wolkowyski/competitor-watch-api).

</details>

<details>
<summary><b>Does it load the store?</b></summary>

It makes eight requests at a time, like a few people browsing, and slows down when the store asks for it. You can lower the number in **Configuración**.

</details>

<details>
<summary><b>Can I try it without a store?</b></summary>

Yes. `tools/demo_store.py` is a PrestaShop store that runs on your computer, with 4,200 articles that do not exist. It has the quirks of a real one, and it can be asked to fail:

```bash
python tools/demo_store.py                                                           # in one terminal
python inventario_electromisiones.py --url http://127.0.0.1:8100 --carpeta demo      # in another
```

`--week 2` is the same store some days later, to see the changes. `--limit 20` makes it answer `429` from the 21st request of each second.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/dev-dark.svg"><img src="docs/img/icons/dev-light.svg" alt="" width="26" align="absmiddle"></picture> Contributing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
ruff check . && ruff format --check .
```

The tests start the invented store and talk to it over real HTTP: retries, limits, cuts, resuming and the window itself. They run on Windows and Linux with every change, and so does the download: it is built, opened and asked for a whole inventory.

<details>
<summary><b>How the code is organized</b></summary>

```text
inventario/
  parsing.py    what the store answers, turned into data. No network
  store.py      requests, retries and pauses
  catalog.py    the articles: saving, resuming and comparing
  export.py     PDF and spreadsheets
  run.py        a whole run, stage by stage
  system.py     what Windows and Linux do in their own way
  cli.py        the console
  ui/           the window: colors, icons, diagram, instruments, table, preview and settings
tests/          against the invented store
tools/          the invented store, and what builds the download
```

Each module only knows the ones above it.

</details>

## <picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/icons/license-dark.svg"><img src="docs/img/icons/license-light.svg" alt="" width="26" align="absmiddle"></picture> License

[MIT](LICENSE) © Braian Leonel Wolkowyski

The licenses of the libraries that go inside the download are in `THIRD-PARTY.txt`, next to it in [Releases](https://github.com/wolkowyski/inventario-electromisiones/releases/latest).

<sub>The pictures show the real program with an invented store: its articles do not exist. It is not sped up.</sub>
