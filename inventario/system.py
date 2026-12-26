"""What each operating system does in its own way."""

import ctypes
import os
import shutil
import subprocess
import sys


def open_file(path):
    """Opens a file or a folder with the program the person uses for it. Raises OSError if it cannot."""
    if sys.platform == "win32":
        os.startfile(path)
        return
    opener = shutil.which("open" if sys.platform == "darwin" else "xdg-open")
    if not opener:
        raise OSError("falta xdg-open, que viene en el paquete xdg-utils")
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    subprocess.Popen([opener, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def prefers_dark():
    """What the person chose in Windows, or in the desktop of Linux, for the programs."""
    if sys.platform == "win32":
        import winreg

        path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
                return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
        except OSError:
            return False
    command = ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"]
    try:
        return "dark" in subprocess.run(command, capture_output=True, text=True, timeout=2).stdout
    except (OSError, subprocess.TimeoutExpired):
        return False


def animations_allowed():
    """Windows has a switch to turn off the animations of the programs."""
    if sys.platform != "win32":
        return True
    enabled = ctypes.c_int(1)
    ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(enabled), 0)  # SPI_GETCLIENTAREAANIMATION
    return bool(enabled.value)


def sharp_letters():
    """Without this, Windows enlarges the window as a picture when the screen is scaled."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except OSError:
            pass  # it was already set


def paint_title_bar(window, color):
    """Makes the title bar match. It needs Windows 11; before that, Windows ignores it."""
    if sys.platform != "win32":
        return
    window.update_idletasks()
    handle = ctypes.windll.user32.GetParent(window.winfo_id())
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    for attribute, value in ((20, int(r < 128)), (35, r | g << 8 | b << 16)):  # dark mode and color of the bar
        data = ctypes.c_int(value)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(handle, attribute, ctypes.byref(data), 4)


def release_libraries():
    """The Linux download looks for libraries in its own folder. The browser and the PDF reader that it opens have to
    use the ones of the system."""
    if getattr(sys, "frozen", False):
        before = os.environ.pop("LD_LIBRARY_PATH_ORIG", None)
        os.environ.pop("LD_LIBRARY_PATH", None)
        if before:
            os.environ["LD_LIBRARY_PATH"] = before
