"""PIF client helper."""
from __future__ import annotations
import json
import os
import socket

SOCKET_PATH = os.environ.get("PIF_SOCKET", "/run/pineapple-identity/pif.sock")

def get_profile(timeout: float = 2.0) -> dict:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(timeout)
        client.connect(SOCKET_PATH)
        client.sendall(b"GET_PROFILE\n")
        data = bytearray()
        while b"\n" not in data:
            chunk = client.recv(4096)
            if not chunk:
                break
            data.extend(chunk)
            if len(data) > 16384:
                raise RuntimeError("PIF response too large")
    if not data:
        raise RuntimeError("empty PIF response")
    result = json.loads(bytes(data).splitlines()[0])
    if "error" in result:
        raise RuntimeError(result["error"])
    return result
