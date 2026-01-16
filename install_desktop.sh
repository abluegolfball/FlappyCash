#!/usr/bin/env bash
set -e

# Installs a desktop launcher for Flappy Cash into ~/.local/share/applications
# - creates a small launcher script `flappycash-launcher.sh` in the project dir
# - writes the .desktop file pointing at that launcher

INSTALL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAUNCHER="$INSTALL_DIR/flappycash-launcher.sh"
DESKTOP_DIR="$HOME/.local/share/applications"
DESKTOP_PATH="$DESKTOP_DIR/FlappyCash.desktop"

mkdir -p "$DESKTOP_DIR"

cat > "$LAUNCHER" <<'SH'
#!/usr/bin/env bash
# Flappy Cash launcher: activate venv if present and run run.sh
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
"
if [ -f "$DIR/.venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  source "$DIR/.venv/bin/activate"
fi
exec bash "$DIR/run.sh"
SH

chmod +x "$LAUNCHER"

# Escape spaces for Exec and Path fields in .desktop
ESCAPED_DIR=$(printf '%s' "$INSTALL_DIR" | sed 's/ /\\ /g')
ICON_PATH="$INSTALL_DIR/assets/dollar.png"
if [ ! -f "$ICON_PATH" ]; then
  ICON_PATH=""
fi

cat > "$DESKTOP_PATH" <<DESKTOP
[Desktop Entry]
Name=Flappy Cash
Comment=Flappy Cash - a simple Flappy-Bird style game
Exec=$ESCAPED_DIR/flappycash-launcher.sh
Path=$ESCAPED_DIR
Icon=$ICON_PATH
Terminal=false
Type=Application
Categories=Game;Arcade;
DESKTOP

chmod 644 "$DESKTOP_PATH"

# Try to update desktop database (may fail on minimal systems)
update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true

echo "Installed desktop launcher to $DESKTOP_PATH"
