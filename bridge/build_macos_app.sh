#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$ROOT/mailvault_bridge.py"
APP="$ROOT/build/MailVault Bridge.app"
CONTENTS="$APP/Contents"
RES="$CONTENTS/Resources"
MACOS="$CONTENTS/MacOS"

if ! command -v osacompile >/dev/null 2>&1; then
  echo "Questo script deve essere eseguito su macOS."
  exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 non trovato. Installa Python 3 da python.org e riprova."
  exit 1
fi
python3 -m py_compile "$SOURCE"

rm -rf "$APP"
mkdir -p "$RES" "$MACOS"
cp "$SOURCE" "$RES/mailvault_bridge.py"

cat > "$MACOS/MailVaultBridge" <<'LAUNCHER'
#!/bin/bash
set -u
RES="$(cd "$(dirname "$0")/../Resources" && pwd)"
PYTHON="$(command -v python3 || true)"
if [ -z "$PYTHON" ]; then
  osascript -e 'display alert "Python 3 non trovato" message "Installa Python 3 da https://www.python.org/downloads/macos/ e riapri MailVault Bridge."'
  exit 1
fi
CMD="cd \"$RES\" && \"$PYTHON\" \"$RES/mailvault_bridge.py\"; echo; echo 'MailVault Bridge terminato. Puoi chiudere questa finestra.'; read -r -n 1 -s -p 'Premi un tasto per chiudere…'"
# Escape a shell command for an AppleScript string literal.
AS_CMD=$(printf '%s' "$CMD" | sed 's/\\/\\\\/g; s/"/\\"/g')
osascript -e 'tell application "Terminal" to activate' -e "tell application \"Terminal\" to do script \"$AS_CMD\""
LAUNCHER
chmod +x "$MACOS/MailVaultBridge"

cat > "$CONTENTS/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleExecutable</key><string>MailVaultBridge</string>
  <key>CFBundleIdentifier</key><string>it.tornil.mailvault.bridge</string>
  <key>CFBundleName</key><string>MailVault Bridge</string>
  <key>CFBundleDisplayName</key><string>MailVault Bridge</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleVersion</key><string>1.0.0</string>
  <key>CFBundleShortVersionString</key><string>1.0.0</string>
  <key>LSMinimumSystemVersion</key><string>12.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST

/usr/bin/plutil -lint "$CONTENTS/Info.plist" >/dev/null
echo "Creato: $APP"
echo "Apri l'app con doppio clic. Per la prima apertura: tasto destro > Apri."
