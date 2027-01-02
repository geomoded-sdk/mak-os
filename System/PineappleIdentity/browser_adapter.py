"""PIF browser adapter dispatcher.

This adapter selects the browser family and provides Pineapple OS branding
for browser-owned UI/diagnostics. It deliberately does not rewrite website-
visible platform APIs or HTTP headers.
"""
from __future__ import annotations
from pif_client import get_profile

SUPPORTED = {"chromium", "firefox", "webkit"}

def browser_branding_context() -> dict:
    profile = get_profile()
    family = profile.get("detected_browser", "unknown")
    return {
        "browser_family": family,
        "supported_adapter": family in SUPPORTED,
        "os_display_name": profile["os_name"],
        "browser_brand": profile["browser_brand"],
        "profile_id": profile["profile_id"],
        "website_platform_token": profile["platform_token"],
        "website_platform_scope": "native-browser-controlled",
    }

if __name__ == "__main__":
    import json
    print(json.dumps(browser_branding_context(), indent=2))
