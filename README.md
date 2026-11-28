# mdview

A small Markdown viewer for GNOME, written in Python with GTK 4, libadwaita
and WebKitGTK.

![Screenshot](docs/screenshot.png)

## Features

- GitHub-flavoured Markdown: tables, strikethrough, task lists, autolinks
- Syntax-highlighted code blocks (Pygments)
- Follows the system light/dark style
- Live reload: the view refreshes, keeping the scroll position, when the file
  changes on disk — handy for watching files that a tool or AI agent is writing
- Links to other `.md` files open in the viewer; web links open in the browser
- Relative image paths work
- Open with the button, drag and drop, or from the file manager

Keyboard shortcuts: `Ctrl+O` open, `Ctrl+R` reload, `Ctrl+W` close.

## Requirements

- Python 3 with PyGObject
- GTK 4, libadwaita 1, WebKitGTK 6.0 (with GObject introspection data)
- [markdown-it-py](https://github.com/executablebooks/markdown-it-py) with `linkify-it-py`
- [Pygments](https://pygments.org/)

On Gentoo: `dev-python/pygobject gui-libs/libadwaita net-libs/webkit-gtk:6
dev-python/markdown-it-py dev-python/linkify-it-py dev-python/pygments`.

On Fedora: `python3-gobject libadwaita webkitgtk6.0 python3-markdown-it-py
python3-linkify-it-py python3-pygments`.

On Debian/Ubuntu: `python3-gi gir1.2-adw-1 gir1.2-webkit-6.0
python3-markdown-it python3-linkify-it python3-pygments`.

## Install

```sh
./install.sh
```

This copies the app to `~/.local/bin/mdview` and adds a desktop entry. To make
it the default viewer for Markdown files:

```sh
xdg-mime default io.github.vzhn.mdview.desktop text/markdown
```

## Usage

```sh
mdview README.md
```

## Development

Checks run in CI on every push and pull request
([.github/workflows/ci.yml](.github/workflows/ci.yml)). To run them locally:

```sh
ruff check . && ruff format --check .                 # lint + formatting
mypy mdview.py tests                                  # needs pygobject-stubs, types-Pygments
shellcheck install.sh
desktop-file-validate data/*.desktop
python3 -m pytest tests                               # needs the runtime dependencies
```

## License

MIT
