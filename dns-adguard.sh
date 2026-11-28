#!/usr/bin/env bash
# Switch Linux (systemd-resolved + NetworkManager) to AdGuard DNS, and undo it.
# Usage: sudo bash dns-adguard.sh on|off
set -euo pipefail
DROPIN=/etc/systemd/resolved.conf.d/zz-adguard.conf
STATE=/var/lib/claude-browser-filter/dns.state   # previous settings, used by "off"
ADGUARD="94.140.14.14 94.140.15.15"

die() { echo "$1" >&2; exit 1; }
[ "$(id -u)" = 0 ] || die "Run with sudo."

case "${1:-}" in
  on)
    if [ -f "$STATE" ]; then
      { read -r uuid; } < "$STATE"
    else
      uuid=$(nmcli -t -f UUID,TYPE connection show --active |
        awk -F: '$2 ~ /^802-(11-wireless|3-ethernet)$/ && !u {u=$1} END {print u}')
      [ -n "$uuid" ] || die "No active Wi-Fi or Ethernet connection found."
      dns=$(nmcli -g ipv4.dns connection show "$uuid")
      auto=$(nmcli -g ipv4.ignore-auto-dns connection show "$uuid")
      mkdir -p "$(dirname "$STATE")"
      printf '%s\n%s\n%s\n' "$uuid" "$dns" "$auto" > "$STATE"
    fi
    mkdir -p "$(dirname "$DROPIN")"
    printf '[Resolve]\nDNS=\nDNS=%s\nDomains=~.\n' "$ADGUARD" > "$DROPIN"
    chmod 644 "$DROPIN"
    nmcli connection modify "$uuid" ipv4.dns "${ADGUARD// /,}" ipv4.ignore-auto-dns yes ;;
  off)
    [ -f "$STATE" ] || die "Nothing to undo: $STATE not found."
    { read -r uuid; read -r dns; read -r auto; } < "$STATE"
    rm -f "$DROPIN"
    nmcli connection modify "$uuid" ipv4.dns "$dns" ipv4.ignore-auto-dns "$auto"
    rm -f "$STATE" ;;
  *) die "Usage: sudo bash dns-adguard.sh on|off" ;;
esac

systemctl restart systemd-resolved
dev=$(nmcli -g GENERAL.DEVICES connection show "$uuid")
{ [ -n "$dev" ] && nmcli device reapply "$dev"; } || echo "Connection not active; applies on next connect."
resolvectl dns
