#!/bin/sh
# Installs mdview for the current user (~/.local).
set -eu
here=$(dirname "$0")
app_id=io.github.vzhn.mdview
apps="$HOME/.local/share/applications"

install -Dm755 "$here/mdview.py" "$HOME/.local/bin/mdview"
mkdir -p "$apps"
# Use the absolute path: ~/.local/bin is not always on the desktop session's PATH.
sed "s|^Exec=mdview|Exec=$HOME/.local/bin/mdview|" \
    "$here/data/$app_id.desktop" > "$apps/$app_id.desktop"
install -Dm644 "$here/data/icons/$app_id.svg" \
    "$HOME/.local/share/icons/hicolor/scalable/apps/$app_id.svg"
update-desktop-database "$apps" 2>/dev/null || true

echo "Installed. Make it the default for .md files with:"
echo "  xdg-mime default $app_id.desktop text/markdown"
