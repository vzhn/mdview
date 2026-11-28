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

Packages are attached to each [GitHub release](https://github.com/vzhn/mdview/releases).

**Debian / Ubuntu** (Debian 13, Ubuntu 24.04 or newer):

```sh
sudo apt install ./mdview_*_all.deb
```

**Fedora:**

```sh
sudo dnf install ./mdview-*.noarch.rpm
```

**Gentoo:** copy `packaging/gentoo/app-text/mdview` into a local overlay, then:

```sh
ebuild mdview-0.1.0.ebuild manifest   # or mdview-9999.ebuild for the git version
emerge --ask app-text/mdview
```

**From source** (any distribution, system-wide):

```sh
meson setup build --prefix=/usr
meson install -C build
```

**Without packaging** (current user only, no root):

```sh
./install.sh
```

To make mdview the default viewer for Markdown files:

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
meson setup build && meson test -C build              # validates desktop + AppStream files
```

## Releasing

1. Bump the version in all four places (the release workflow refuses a tag
   that does not match them):
   - `meson.build`
   - `debian/changelog` (add an entry, e.g. with `dch -v X.Y.Z`)
   - `packaging/rpm/mdview.spec` (`Version:` and a `%changelog` entry)
   - `data/io.github.vzhn.mdview.metainfo.xml` (a new `<release>` entry)
2. Copy the Gentoo ebuild to the new version:
   `git mv packaging/gentoo/app-text/mdview/mdview-OLD.ebuild …/mdview-X.Y.Z.ebuild`
3. Commit, then tag and push:

   ```sh
   git tag vX.Y.Z && git push origin main vX.Y.Z
   ```

The [release workflow](.github/workflows/release.yml) builds the source
tarball, the `.deb` (Debian 13) and the `.rpm` (latest Fedora), and publishes
them as a GitHub release.

## License

MIT
