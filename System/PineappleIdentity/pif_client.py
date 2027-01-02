"""Client helper for Pineapple Identity Framework."""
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
        chunks = []
        while True:
            chunk = client.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
            if b"\n" in chunk:
                break
    result = json.loads(b"".join(chunks).splitlines()[0])
    if "error" in result:
        raise RuntimeError(result["error"])
    return result
