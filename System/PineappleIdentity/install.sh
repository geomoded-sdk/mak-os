#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
DESTDIR=${DESTDIR:-}
install -d "${DESTDIR}/usr/lib/pineapple-identity" "${DESTDIR}/etc/systemd/system"
install -m 0644 "$ROOT/pif_service.py" "$ROOT/pif_client.py" "$ROOT/browser_adapter.py" "${DESTDIR}/usr/lib/pineapple-identity/"
install -m 0644 "$ROOT/pineapple-identity.service" "${DESTDIR}/etc/systemd/system/"
if [ ! -e "${DESTDIR}/etc/pineapple-identity/profile.json" ]; then
  install -d "${DESTDIR}/etc/pineapple-identity"
  install -m 0644 "$ROOT/profile.example.json" "${DESTDIR}/etc/pineapple-identity/profile.json"
fi
if [ -z "${DESTDIR}" ]; then
  systemctl daemon-reload
  systemctl enable --now pineapple-identity.service
fi
