<p align="center">
  <img src="assets/icon/icon.png" alt="Prospero" width="128" height="128">
</p>

<h1 align="center">Prospero</h1>

<p align="center">
  A fast, keyboard-driven launcher for Windows and Linux.
</p>

<p align="center">
  A fast, keyboard-driven command palette — Your pocket magician for quick needs. Everything you need, the moment you need it, solved the way you need it.
</p>

> [!WARNING]
> It is still young and under active development, but the core launcher is already usable day to day.

> New here? Take a look at [FEATURES.md](docs/FEATURES.md) for the full list of what works today, what is being built, and what is planned.

<!-- ## Screenshots -->

![Main window](docs/assets/main_window.gif)

## Quick start

**Option 1: installer / prebuilt package (recommended)**

Windows:

1. Go to the [Releases](https://github.com/VasigaranAndAngel/Prospero/releases) page.
2. Download the latest `ProsperoSetup-*.exe`.
3. Run the installer, then launch Prospero.
4. Press `Alt + Space` anywhere to open it.

Linux:

1. Go to the [Releases](https://github.com/VasigaranAndAngel/Prospero/releases) page.
2. Download the latest `Prospero-*-linux-x86_64.tar.xz` and extract it.
3. Enter the extracted `Prospero-*` directory and run `./install.sh` to install it into `~/.local/opt/prospero` and add it to your application menu. You can also run `Prospero/Prospero` from there without installing.
4. Press `Alt + Space` anywhere to open it.

To uninstall on Linux, run `~/.local/opt/prospero/uninstall.sh`. KDE/GNOME-style desktops also show an **Uninstall Prospero** action in the application's context menu. Settings and app data are kept by default; pass `--purge-data` to delete them too.

Prospero installs each release into its own version directory. Updates are downloaded and extracted next to the current version, then a stable launcher/`current` symlink switches to the new version. After installation, the app offers a restart you can trigger from the updater result. Because the layout changed, installations from before this release need one manual reinstall; user configuration and data are not touched.

**Option 2: run from source**

You need Python 3.12 (on Windows or Linux). The project uses [uv](https://docs.astral.sh/uv/) for dependencies.

```sh
uv sync --locked --all-extras --dev
uv run python src/main.py
```

> On Linux, `pynput` needs access to the input devices for the global hotkey. It works out of the box on X11; under Wayland the `Alt + Space` hotkey may need the compositor to allow global shortcuts (see [FEATURES.md](docs/FEATURES.md)).

## Basic controls

| Action                     | Keys                        |
| -------------------------- | --------------------------- |
| Open / Select all (query)  | `Alt + Space`               |
| Next result                | `Tab` or `Down`             |
| Previous result            | `Shift + Tab` or `Up`       |
| Select result              | `Click`                     |
| Run the selected result    | `Enter` or `Double Click`   |
| Close the window           | `Esc`                       |
| Move the window            | Drag it with the mouse      |

## What it can do (quick list)

Full details, examples, and developer notes for every item live in [FEATURES.md](docs/FEATURES.md).

**Search & launcher**
- Fuzzy search — *implemented*

**Providers**
- **Calculator**: math, units, multiple sums, variables — *implemented* | *More planned*
- **Applications**: launch Start Menu / UWP apps (Windows) or `.desktop` entries (Linux), optional recent files — *Partially implemented* | *More Planned*
- **Commands**: power options, updater, version, etc. — *implemented* | *More planned*
- **Color**, **File System**, **Volume**, **Terminal**, **Clipboard** and more — *planned*

**Look & feel**
- System / Dark / Light mode and custom TOML themes — *Not implemented*
- Highly customizable query box placeholder with time, app, and system info — *Partially implemented*
- Settings window — *Under construction*
- Customizable look and animations — *Planned*

**Under the hood**
- TOML config file that reloads when it changes — *Partially implemented*
- Command-line arguments for config, theme, debug, offline, and more — *Partially implemented*
- CLI mode for the one who need it — *Partially implemented*
- Auto-updater from GitHub releases — *implemented*
- Grammar, Tags and aliases, Query preset, VIM mode — *planned*

## Configuration

Prospero keeps its settings in a single TOML file:

```
Windows: %USERPROFILE%\.config\Prospero\Prospero.toml
Linux:   ~/.config/Prospero/Prospero.toml
```

The file is created with sensible defaults the first time you run the app, and Prospero watches it, so changes apply without a restart. You can point at a different file with the `--config` argument. *Not implemented yet*

Themes are also TOML files. The theme in use is chosen by three settings: `theme_mode` (`System`, `Dark`, or `Light`), `dark_theme`, and `light_theme`. Pass `--theme`, `--dark-theme`, or `--light-theme` on the command line to override them for a single run. *Not implemented yet*

## Command-line arguments

```
prospero [options]
```

| Argument                        | What it does                                                          |
| ------------------------------- | --------------------------------------------------------------------- |
| `-v`, `--version`               | Print the version and exit                                            |
| `-c`, `--config <path>`         | Use a specific config file *Not implemented yet*                      |
| `-d`, `--debug`                 | Enable debug logging and the debug provider                           |
| `--cli`                         | Run in the terminal instead of the window *for the one who need this* |
| `--hidden`                      | Start without showing the window (used by startup entries)            |
| `--theme <path>`                | Use one theme file for both dark and light                            |
| `--dark-theme <path>`           | Set the dark theme file                                               |
| `--light-theme <path>`          | Set the light theme file                                              |
| `--offline`                     | Never connect to the internet                                         |
| `--update-domain <url>`         | Use a custom update server                                            |

## Build & development

```sh
# install everything (including dev tools if needed)
uv sync --locked --all-extras --dev

# run the tests
uv run pytest

# build a standalone app (Windows: dist/Prospero; Linux: dist/Prospero/)
uv run PyInstaller prospero.spec --clean --noconfirm
```

On Linux, the release tarball bundles `packaging/linux/install.sh` and a `.desktop` file so the
frozen build can be installed into `~/.local` without root. On Windows, the stable
`ProsperoLauncher.exe` is built from `launcher/` with Cargo and is installed next to the
versioned app directories.

## License

Released under the [MIT License](LICENSE) with ❤️.
