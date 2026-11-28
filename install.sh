#!/bin/sh
# Installs mdview for the current user (~/.local).
set -e
here=$(dirname "$0")
install -Dm755 "$here/mdview.py" "$HOME/.local/bin/mdview"
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/io.github.vzhn.mdview.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Markdown Viewer
Comment=View Markdown files
Exec=$HOME/.local/bin/mdview %F
Icon=text-x-generic
Terminal=false
Categories=Utility;Viewer;GTK;
MimeType=text/markdown;text/x-markdown;
StartupNotify=true
DESK
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
echo "Installed. Make it the default for .md files with:"
echo "  xdg-mime default io.github.vzhn.mdview.desktop text/markdown"
