#!/bin/sh
set -eu

# Run on an Ubuntu VM after copying app.py next to this script.
if [ "$(id -u)" -ne 0 ]; then
    echo "Запустите скрипт через sudo" >&2
    exit 1
fi

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
install -d -m 0755 /opt/booklog
install -m 0644 "$SCRIPT_DIR/app.py" /opt/booklog/app.py

cat > /etc/systemd/system/booklog.service <<'EOF'
[Unit]
Description=Booklog web service
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=nobody
Group=nogroup
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
WorkingDirectory=/opt/booklog
Environment=PORT=80
ExecStart=/usr/bin/python3 /opt/booklog/app.py
Restart=on-failure
RestartSec=3
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now booklog.service
systemctl restart booklog.service
systemctl --no-pager --full status booklog.service
