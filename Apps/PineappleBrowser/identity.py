"""Pineapple Browser identity policy.

This module selects an advertised compatibility profile for Pineapple Browser.
It does not change the kernel, DMI data, system identity, or other browsers.
The macOS profile is intended only for explicit compatibility testing.
"""
from __future__ import annotations

import os
import threading
from dataclasses import dataclass


@dataclass(frozen=True)
class BrowserIdentity:
    platform: str
    user_agent: str
    compatibility_profile: str


PINEAPPLE = BrowserIdentity(
    platform="Pineapple",
    user_agent=(
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) PineappleBrowser/1.0 Safari/537.36"
    ),
    compatibility_profile="pineapple",
)

# A generic macOS-shaped profile for local compatibility testing only.
MACOS_TEST = BrowserIdentity(
    platform="MacIntel",
    user_agent=(
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
        "Safari/605.1.15"
    ),
    compatibility_profile="macos-test",
)


class IdentitySelector:
    """Select 6 macOS test responses in each 80 identity requests.

    Selection is disabled unless PINEAPPLE_IDENTITY_TEST_MODE=1 is set.
    The sequence is process-local and thread-safe. Production defaults to
    the truthful Pineapple identity on every call.
    """

    def __init__(self, mac_slots: int = 6, cycle_size: int = 80) -> None:
        if cycle_size <= 0 or not 0 <= mac_slots <= cycle_size:
            raise ValueError("expected 0 <= mac_slots <= cycle_size and cycle_size > 0")
        self.mac_slots = mac_slots
        self.cycle_size = cycle_size
        self._counter = 0
        self._lock = threading.Lock()

    def next_identity(self) -> BrowserIdentity:
        if os.environ.get("PINEAPPLE_IDENTITY_TEST_MODE") != "1":
            return PINEAPPLE

        with self._lock:
            slot = self._counter % self.cycle_size
            self._counter += 1

        # Place exactly mac_slots test responses across each complete cycle.
        mac_positions = {
            (index * self.cycle_size) // self.mac_slots
            for index in range(self.mac_slots)
        } if self.mac_slots else set()
        if slot in mac_positions:
            return MACOS_TEST
        return PINEAPPLE


_default_selector = IdentitySelector()


def get_browser_identity() -> BrowserIdentity:
    """Return the identity profile for Pineapple Browser."""
    return _default_selector.next_identity()
