#!/usr/bin/env python3
"""Install the bundled Persian fonts (assets/fonts/*.ttf) into the current user's font folder.

    python3 scripts/install_fonts.py           # install
    python3 scripts/install_fonts.py --list    # show what would be copied where

macOS: ~/Library/Fonts   Linux: ~/.local/share/fonts (then fc-cache)   Windows: %LOCALAPPDATA%\\Microsoft\\Windows\\Fonts
On Windows the fonts are copied for the current user; Office picks them up after a restart.
On Windows 10 1809+ per-user fonts also need a registry entry, which this script adds.
"""
import argparse
import glob
import os
import platform
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "fonts")


def target_dir():
    system = platform.system()
    if system == "Darwin":
        return os.path.expanduser("~/Library/Fonts")
    if system == "Windows":
        return os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "Microsoft", "Windows", "Fonts")
    return os.path.expanduser("~/.local/share/fonts")


def register_windows(path):
    import winreg  # only on Windows
    name = os.path.splitext(os.path.basename(path))[0] + " (TrueType)"
    key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows NT\CurrentVersion\Fonts")
    winreg.SetValueEx(key, name, 0, winreg.REG_SZ, path)
    winreg.CloseKey(key)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--list", action="store_true", help="only print what would be installed")
    args = ap.parse_args(argv)
    fonts = sorted(glob.glob(os.path.join(SRC, "*.ttf")))
    dst = target_dir()
    if args.list:
        for f in fonts:
            print("%s -> %s" % (os.path.basename(f), dst))
        return 0
    os.makedirs(dst, exist_ok=True)
    for f in fonts:
        out = os.path.join(dst, os.path.basename(f))
        shutil.copy2(f, out)
        if platform.system() == "Windows":
            register_windows(out)
        print("installed %s" % out)
    if platform.system() == "Linux" and shutil.which("fc-cache"):
        subprocess.run(["fc-cache", "-f", dst], check=False)
    print("Restart Word, PowerPoint or LibreOffice to see the new fonts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
