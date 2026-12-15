# USD Visual Diff
## A GUI for seeing the differences between two USD files

To run:

```
uv run usd-vdiff file1 file2
```

## Requirements

Only [uv](https://docs.astral.sh/uv/) is needed to install and run the tool: it fetches Python 3.14 and all Python dependencies (prebuilt wheels, nothing is compiled).

### Supported platforms

- Linux x86_64 (glibc 2.34 or newer) and aarch64 (glibc 2.39 or newer). musl-based distros such as Alpine are not supported.
- macOS (Intel and Apple Silicon)
- Windows x64. Windows on ARM is not supported, since `usd-core` has no wheel for it.

### Linux system libraries

The PySide6 wheels include Qt, but Qt needs some system libraries and a display (X11 or Wayland). Desktop installs usually have them already. Minimal systems (containers, WSL, server images) may need them installed.

Debian/Ubuntu:

```
sudo apt install libgl1 libegl1 libxkbcommon0 libxkbcommon-x11-0 libxcb-cursor0 \
    libfontconfig1 libfreetype6 libdbus-1-3 libglib2.0-0
```

Fedora:

```
sudo dnf install mesa-libGL mesa-libEGL libxkbcommon libxkbcommon-x11 xcb-util-cursor \
    fontconfig freetype dbus-libs glib2
```

Arch:

```
sudo pacman -S mesa libxkbcommon libxkbcommon-x11 xcb-util-cursor fontconfig freetype2 dbus glib2
```

If the app fails with `Could not load the Qt platform plugin "xcb"`, run it with `QT_DEBUG_PLUGINS=1` to see which library is missing.
