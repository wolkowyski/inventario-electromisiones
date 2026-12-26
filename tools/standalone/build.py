"""Builds the program that is downloaded from Releases, for the system it runs on. It works without Python: a single
.exe on Windows, and a folder in a .tar.gz on Linux.

    python -m pip install -r requirements-build.txt
    python tools/standalone/build.py          leaves it in dist/"""

import re
import shutil
import sys
import sysconfig
from importlib import metadata
from pathlib import Path

import PyInstaller.__main__

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = sys.platform == "win32"
# Big parts of Pillow and lxml that this program never uses.
LEFT_OUT = ("PIL._avif", "PIL._webp", "PIL._imagingcms", "lxml.objectify", "lxml.html.diff", "lxml.isoschematron")
FOLDER = "inventario-electromisiones-linux-x64"  # without the version: the button of the README gets the last one


def third_party():
    """The licenses of what goes inside the program, which ask to travel with it."""
    names, pending = [], ["requests", "beautifulsoup4", "lxml", "fpdf2", "pillow"]
    while pending:
        name = pending.pop()
        package = metadata.distribution(name)
        if package.name in names:
            continue
        names.append(package.name)
        needed = [r for r in package.requires or [] if "extra ==" not in r]
        pending += [re.match(r"[\w.\-]+", r)[0] for r in needed]
    places = (Path(sys.base_prefix) / "LICENSE.txt", Path(sysconfig.get_path("stdlib")) / "LICENSE.txt")
    parts = [("Python " + sys.version.split()[0], next(p for p in places if p.is_file()).read_text(encoding="utf-8"))]
    for name in sorted(names, key=str.lower):
        package = metadata.distribution(name)
        files = [f for f in package.files or [] if re.match(r"(?i)(licen[sc]e|copying|notice)", f.name)]
        texts = [f.locate().read_text(encoding="utf-8", errors="replace") for f in files]
        about = package.metadata.get("License-Expression") or package.metadata.get("License") or ""
        parts.append(
            (f"{package.name} {package.version}  {about.splitlines()[0] if about else ''}", "\n\n".join(texts))
        )
    line = "=" * 78
    intro = (
        "This program includes these libraries, each one under its own license. fpdf2 is under the LGPL: the code of\n"
        "the program and the way to build it with another version of fpdf2 are in\n"
        "https://github.com/wolkowyski/inventario-electromisiones\n"
    )
    return intro + "".join(f"\n\n{line}\n{title.strip()}\n{line}\n\n{text.strip()}\n" for title, text in parts)


def main():
    name = "InventarioElectroMisiones" if WINDOWS else "inventario-electromisiones"
    output, work = ROOT / "dist", ROOT / "build"
    options = [
        "--noconfirm",
        "--clean",
        "--log-level=WARN",
        f"--name={name}",
        f"--workpath={work}",
        f"--specpath={work}",
    ]
    options += ["--hidden-import=PIL._tkinter_finder"]  # Pillow asks for it by name, and only on Linux
    options += [f"--exclude-module={module}" for module in LEFT_OUT]
    if WINDOWS:
        options += ["--onefile", "--noconsole", f"--icon={ROOT / 'assets/icon.ico'}", f"--distpath={output}"]
    else:
        options += ["--onedir", "--strip", f"--distpath={work / 'program'}"]
    PyInstaller.__main__.run([*options, str(ROOT / "inventario_gui.py")])

    if WINDOWS:
        (output / "THIRD-PARTY.txt").write_text(third_party(), encoding="utf-8")
        made = output / f"{name}.exe"
    else:
        folder = output / FOLDER
        shutil.rmtree(folder, ignore_errors=True)
        shutil.copytree(work / "program" / name, folder, symlinks=True)
        shutil.copy(HERE / "LEEME.txt", folder)
        shutil.copy(ROOT / "LICENSE", folder / "LICENSE.txt")
        (folder / "THIRD-PARTY.txt").write_text(third_party(), encoding="utf-8")
        made = Path(shutil.make_archive(str(folder), "gztar", output, FOLDER))
    print(f"{made.name}: {made.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
