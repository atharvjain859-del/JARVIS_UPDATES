#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
if [[ "$(lsb_release -rs 2>/dev/null || true)" != "24.04" ]]; then echo "Ubuntu 24.04 LTS required." >&2; exit 1; fi
if [[ $EUID -ne 0 ]]; then echo "Run: sudo bash install_vm_service.sh" >&2; exit 1; fi
if [[ -e /opt/jarvis-vm/server/jarvis_vm_server.py ]]; then echo "Existing install found; refusing to overwrite." >&2; exit 1; fi
if ! systemctl is-active --quiet tailscaled; then echo "Tailscale must be active before installation." >&2; exit 1; fi
if ! id jarvis >/dev/null 2>&1; then useradd --system --home-dir /var/lib/jarvis --shell /usr/sbin/nologin jarvis; fi
install -d -m 0750 -o root -g root /opt/jarvis-vm/server /etc/jarvis
install -d -m 0750 -o jarvis -g jarvis /var/lib/jarvis
install -m 0640 -o root -g root "$ROOT_DIR/server/jarvis_vm_server.py" /opt/jarvis-vm/server/
TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
umask 077
cat > /etc/jarvis/jarvis.env <<EOF
JARVIS_API_TOKEN=$TOKEN
JARVIS_BIND=0.0.0.0
JARVIS_PORT=8765
JARVIS_DATA_DIR=/var/lib/jarvis
EOF
chmod 0600 /etc/jarvis/jarvis.env
install -m 0644 "$ROOT_DIR/systemd/jarvis-vm.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now jarvis-vm.service
echo "Installed. Verify with: systemctl status jarvis-vm --no-pager"
echo "Token is stored in /etc/jarvis/jarvis.env; never commit or share it."
echo "Before remote access, restrict TCP 8765 to the trusted Tailscale network."
