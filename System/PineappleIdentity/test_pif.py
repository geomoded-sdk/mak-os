#!/usr/bin/env python3
"""Offline tests for PIF profile validation and process-family matching."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).with_name("pif_service.py")
spec = importlib.util.spec_from_file_location("pif_service", MODULE)
pif = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pif)

class PIFTests(unittest.TestCase):
    def test_browser_families(self):
        self.assertEqual(next(n for n, r in pif.BROWSER_RULES if r.search("chrome chrome")), "chromium")
        self.assertEqual(next(n for n, r in pif.BROWSER_RULES if r.search("firefox")), "firefox")
        self.assertEqual(next(n for n, r in pif.BROWSER_RULES if r.search("epiphany")), "webkit")

    def test_unknown_process(self):
        self.assertEqual(pif.identify_process(None)["family"], "unknown")

    def test_default_profile_is_pineapple_branded_and_truthful(self):
        self.assertEqual(pif.DEFAULT["os_name"], "Pineapple OS")
        self.assertEqual(pif.DEFAULT["os_family"], "linux")
        self.assertEqual(pif.DEFAULT["platform_token"], "Linux")

if __name__ == "__main__":
    unittest.main()
