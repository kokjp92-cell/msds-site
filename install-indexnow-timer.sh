#!/usr/bin/env bash
set -euo pipefail

if (( EUID != 0 )); then
  echo 'Run this installer with sudo.' >&2
  exit 1
fi

test -x /usr/local/bin/msdsmoa-indexnow
test -s /var/lib/msdsmoa-indexnow/state.json

unit_dir=/etc/systemd/system
work_dir=$(mktemp -d)
trap 'rm -f "$work_dir/msdsmoa-indexnow.service" "$work_dir/msdsmoa-indexnow.timer"; rmdir "$work_dir"' EXIT

cat > "$work_dir/msdsmoa-indexnow.service" <<'UNIT'
[Unit]
Description=Notify IndexNow of changed MSDS Moa URLs
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/msdsmoa-indexnow notify
TimeoutStartSec=15min
UMask=0077
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/var/lib/msdsmoa-indexnow
UNIT

cat > "$work_dir/msdsmoa-indexnow.timer" <<'UNIT'
[Unit]
Description=Check MSDS Moa URLs for IndexNow every 30 minutes

[Timer]
OnActiveSec=5min
OnUnitInactiveSec=30min
AccuracySec=1min

[Install]
WantedBy=timers.target
UNIT

systemd-analyze verify "$work_dir/msdsmoa-indexnow.service" "$work_dir/msdsmoa-indexnow.timer"
install -m 644 "$work_dir/msdsmoa-indexnow.service" "$unit_dir/msdsmoa-indexnow.service"
install -m 644 "$work_dir/msdsmoa-indexnow.timer" "$unit_dir/msdsmoa-indexnow.timer"
systemctl daemon-reload
systemctl enable --now msdsmoa-indexnow.timer
systemctl is-enabled msdsmoa-indexnow.timer
systemctl list-timers --all msdsmoa-indexnow.timer --no-pager
