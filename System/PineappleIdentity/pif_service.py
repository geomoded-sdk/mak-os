#!/usr/bin/env python3
"""PIF v1: detect the connecting browser process and return Pineapple branding.

The service uses Linux SO_PEERCRED to identify the local client process.
It reports the truthful platform family separately from Pineapple's OS brand.
"""
from __future__ import annotations
import json
import os
import re
import socket
import stat
from pathlib import Path

SOCKET_PATH = Path(os.environ.get("PIF_SOCKET", "/run/pineapple-identity/pif.sock"))
PROFILE_PATH = Path(os.environ.get("PIF_PROFILE", "/etc/pineapple-identity/profile.json"))
DEFAULT = {
    "schema": 1, "profile_id": "pineapple", "os_name": "Pineapple OS",
    "os_family": "linux", "platform_token": "Linux",
    "browser_brand": "Pineapple", "mode": "truthful-branding"
}
BROWSER_RULES = (
    ("chromium", re.compile(r"chrom(e|ium)|brave|vivaldi|opera", re.I)),
    ("firefox", re.compile(r"firefox|librewolf|waterfox", re.I)),
    ("webkit", re.compile(r"webkit|epiphany|gnome-web", re.I)),
)

def load_profile() -> dict:
    if not PROFILE_PATH.exists():
        return DEFAULT.copy()
    data = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise ValueError("unsupported PIF profile schema")
    if data.get("os_family") != "linux" or data.get("platform_token") != "Linux":
        raise ValueError("PIF reports the real Linux platform family in v1")
    for key in ("profile_id", "os_name", "browser_brand", "mode"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"invalid profile field: {key}")
    return data

def peer_pid(conn: socket.socket) -> int | None:
    if not hasattr(socket, "SO_PEERCRED"):
        return None
    raw = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
    _pid, _uid, _gid = __import__("struct").unpack("3i", raw)
    return _pid

def identify_process_name(combined: str) -> str:
    return next((name for name, pattern in BROWSER_RULES if pattern.search(combined)), "other")

def identify_process(pid: int | None) -> dict:
    if pid is None or pid <= 0:
        return {"family": "unknown", "process": "unknown"}
    base = Path(f"/proc/{pid}")
    try:
        process = (base / "comm").read_text(encoding="utf-8").strip()
    except OSError:
        process = "unknown"
    try:
        executable = os.path.basename(os.readlink(base / "exe"))
    except OSError:
        executable = process
    combined = f"{process} {executable}"
    family = identify_process_name(combined)
    return {"family": family, "process": process[:128]}

def handle(conn: socket.socket) -> dict:
    request = conn.recv(4096).decode("utf-8", "replace").strip()
    if request != "GET_PROFILE":
        return {"error": "unsupported request"}
    profile = load_profile()
    browser = identify_process(peer_pid(conn))
    return {**profile, "detected_browser": browser["family"],
            "client_process": browser["process"],
            "adapter_required": browser["family"] in {"chromium", "firefox", "webkit"}}

def main() -> None:
    SOCKET_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        SOCKET_PATH.unlink()
    except FileNotFoundError:
        pass
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
        server.bind(str(SOCKET_PATH))
        os.chmod(SOCKET_PATH, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IWGRP | stat.S_IROTH | stat.S_IWOTH)
        server.listen(32)
        while True:
            conn, _ = server.accept()
            with conn:
                try:
                    response = handle(conn)
                except Exception as exc:
                    response = {"error": str(exc)}
                conn.sendall((json.dumps(response, separators=(",", ":")) + "\n").encode())

if __name__ == "__main__":
    main()
