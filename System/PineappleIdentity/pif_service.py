#!/usr/bin/env python3
"""Local Pineapple Identity Framework service (stdlib only).

Serves a truthful OS/browser branding profile over a Unix-domain socket.
It intentionally preserves the Linux platform token; browser adapters must
not claim unsupported platform identities.
"""
from __future__ import annotations
import json
import os
import socket
import stat
from pathlib import Path

SOCKET_PATH = Path(os.environ.get("PIF_SOCKET", "/run/pineapple-identity/pif.sock"))
PROFILE_PATH = Path(os.environ.get("PIF_PROFILE", "/etc/pineapple-identity/profile.json"))
DEFAULT = {
    "schema": 1,
    "profile_id": "pineapple",
    "os_name": "Pineapple OS",
    "os_family": "linux",
    "platform_token": "Linux",
    "browser_brand": "Pineapple",
    "mode": "truthful-branding",
}

def load_profile() -> dict:
    if not PROFILE_PATH.exists():
        return DEFAULT.copy()
    data = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise ValueError("unsupported PIF profile schema")
    # The platform family is deliberately immutable in this release.
    if data.get("os_family") != "linux" or data.get("platform_token") != "Linux":
        raise ValueError("PIF v1 cannot override the real platform family")
    for key in ("profile_id", "os_name", "browser_brand", "mode"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"invalid profile field: {key}")
    return data

def main() -> None:
    SOCKET_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        SOCKET_PATH.unlink()
    except FileNotFoundError:
        pass
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
        server.bind(str(SOCKET_PATH))
        os.chmod(SOCKET_PATH, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IWGRP)
        server.listen(16)
        while True:
            conn, _ = server.accept()
            with conn:
                try:
                    request = conn.recv(4096).decode("utf-8").strip()
                    if request != "GET_PROFILE":
                        response = {"error": "unsupported request"}
                    else:
                        response = load_profile()
                except Exception as exc:
                    response = {"error": str(exc)}
                conn.sendall((json.dumps(response, separators=(",", ":")) + "\n").encode())

if __name__ == "__main__":
    main()
