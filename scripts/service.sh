#!/usr/bin/env bash
# Manage the ACIP background service: your user only, no sudo, no extra OS permissions.
#   macOS: LaunchAgent (launchd)      Linux: systemd --user unit
# Usage: scripts/service.sh install | start | stop | restart | status | logs | uninstall | migrate
#   migrate: replaces a legacy "com.<name>.commandcenter" LaunchAgent with com.acip.server (data untouched)
set -euo pipefail

CODE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
PY="$CODE/.venv/bin/python"; [ -x "$PY" ] || PY="$(command -v python3)"
# Resolve the data folder exactly as the app does (ACIP_DATA_DIR > JFA_DATA_DIR > OS default)
DATA="$("$PY" -c 'import sys; sys.path.insert(0, sys.argv[1]); import paths; print(paths.DATA_HOME)' "$CODE/scripts")"
TZNAME="$("$PY" -c 'import sys; sys.path.insert(0, sys.argv[1]); import userprofile; print(userprofile.load()["timezone"])' "$CODE/scripts")"
PORT="${ACIP_PORT:-8765}"
OS="$(uname -s)"
LABEL="com.acip.server"

# ---------------- macOS (launchd) ----------------
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"

mac_write() {
  mkdir -p "$DATA/logs" "$HOME/Library/LaunchAgents"
  cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>$PY</string>
    <string>$CODE/dashboard/server.py</string>
    <string>--port</string><string>$PORT</string>
  </array>
  <key>WorkingDirectory</key><string>$CODE</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>30</integer>
  <key>ProcessType</key><string>Background</string>
  <key>Umask</key><integer>63</integer>
  <key>StandardOutPath</key><string>$DATA/logs/launchd.out</string>
  <key>StandardErrorPath</key><string>$DATA/logs/launchd.err</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>ACIP_DATA_DIR</key><string>$DATA</string>
    <key>JFA_DATA_DIR</key><string>$DATA</string>
    <key>PATH</key><string>$CODE/.venv/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
    <key>HOME</key><string>$HOME</string>
    <key>LANG</key><string>en_US.UTF-8</string>
    <key>TZ</key><string>$TZNAME</string>
  </dict>
</dict>
</plist>
EOF
  chmod 600 "$PLIST"
  plutil -lint "$PLIST" >/dev/null
}

mac() {
  case "$1" in
    install)   mac_write; launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
               launchctl bootstrap "$DOMAIN" "$PLIST"; echo "installed and started ($LABEL)" ;;
    start)     launchctl bootstrap "$DOMAIN" "$PLIST" 2>/dev/null || launchctl kickstart "$DOMAIN/$LABEL"; echo "started" ;;
    stop)      launchctl bootout "$DOMAIN/$LABEL" && echo "stopped" ;;
    restart)   launchctl kickstart -k "$DOMAIN/$LABEL" && echo "restarted" ;;
    status)    launchctl print "$DOMAIN/$LABEL" 2>/dev/null | grep -E "^\s+(state|pid|last exit code|runs) =" || echo "not loaded" ;;
    uninstall) launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true; rm -f "$PLIST"; echo "removed (data and code untouched)" ;;
    migrate)   local found=0 old lbl
               for old in "$HOME"/Library/LaunchAgents/com.*.commandcenter.plist; do
                 [ -f "$old" ] || continue
                 found=1; lbl="$(basename "$old" .plist)"
                 launchctl bootout "$DOMAIN/$lbl" 2>/dev/null || true
                 mkdir -p "$DATA/backups" && mv "$old" "$DATA/backups/$lbl.plist.bak"
                 echo "legacy service $lbl stopped; its plist is kept at $DATA/backups/$lbl.plist.bak"
               done
               [ "$found" = 1 ] || echo "no legacy service found"
               mac install ;;
  esac
}

# ---------------- Linux (systemd --user) ----------------
UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
UNIT="$UNIT_DIR/acip.service"

linux_write() {
  mkdir -p "$DATA/logs" "$UNIT_DIR"
  cat > "$UNIT" <<EOF
[Unit]
Description=ACIP - Agentic Career Intelligence Platform (dashboard + scheduler)
After=network-online.target

[Service]
ExecStart=$PY $CODE/dashboard/server.py --port $PORT
WorkingDirectory=$CODE
Environment=ACIP_DATA_DIR=$DATA
Environment=PATH=$CODE/.venv/bin:/usr/local/bin:/usr/bin:/bin
Environment=TZ=$TZNAME
Restart=always
RestartSec=30
UMask=0077
StandardOutput=append:$DATA/logs/service.out
StandardError=append:$DATA/logs/service.err
NoNewPrivileges=true

[Install]
WantedBy=default.target
EOF
  chmod 600 "$UNIT"
  systemctl --user daemon-reload
}

linux() {
  case "$1" in
    install|migrate) linux_write; systemctl --user enable --now acip.service; echo "installed and started (acip.service)"
               echo "tip: to keep it running while logged out: loginctl enable-linger \$USER" ;;
    start)     systemctl --user start acip.service && echo "started" ;;
    stop)      systemctl --user stop acip.service && echo "stopped" ;;
    restart)   systemctl --user restart acip.service && echo "restarted" ;;
    status)    systemctl --user show acip.service -p ActiveState -p MainPID -p NRestarts 2>/dev/null || echo "not loaded" ;;
    uninstall) systemctl --user disable --now acip.service 2>/dev/null || true; rm -f "$UNIT"
               systemctl --user daemon-reload; echo "removed (data and code untouched)" ;;
  esac
}

CMD="${1:-status}"
case "$CMD" in
  install|start|stop|restart|status|uninstall|migrate) ;;
  logs) tail -n 40 "$DATA/logs/server.log" "$DATA/logs/"{launchd,service}.err 2>/dev/null || true; exit 0 ;;
  *) echo "usage: $0 install|start|stop|restart|status|logs|uninstall|migrate"; exit 2 ;;
esac
case "$OS" in
  Darwin) mac "$CMD" ;;
  Linux)  linux "$CMD" ;;
  *)      echo "Unsupported OS: $OS (macOS and Linux are supported)"; exit 2 ;;
esac
if [ "$CMD" = status ]; then
  curl -s -o /dev/null -w "dashboard http %{http_code}\n" "http://127.0.0.1:$PORT/api/overview" || true
fi
