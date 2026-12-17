#!/usr/bin/env bash
# LIL Lab Kit installer for Ubuntu (24.04 and later). No sudo needed; installs for the current user only.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/lil/labkit"
BIN="$HOME/.local/bin"

if ! command -v python3 >/dev/null; then
  echo "Python 3 is missing. Install it with: sudo apt install python3" >&2; exit 1
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || {
  echo "Python 3.10 or newer is needed. Update Ubuntu, then try again." >&2; exit 1; }

echo "Checking kit files..."
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "Kit files do not match SHA256SUMS. Download the kit again from LIL." >&2; exit 1; }

mkdir -p "$DEST" "$BIN"
cp "$HERE/lil-check.pyz" "$HERE/kit.json" "$DEST/"
cat > "$BIN/lil-check" <<WRAP
#!/usr/bin/env bash
exec python3 "$DEST/lil-check.pyz" "\$@"
WRAP
chmod +x "$BIN/lil-check"

"$BIN/lil-check" setup
echo "Installed lil-check $(python3 "$DEST/lil-check.pyz" --version | awk '{print $2}') to $DEST"
case ":$PATH:" in
  *":$BIN:"*) echo "Next: run  lil-check doctor" ;;
  *) echo "Close and reopen the terminal, then run: lil-check doctor" ;;
esac
