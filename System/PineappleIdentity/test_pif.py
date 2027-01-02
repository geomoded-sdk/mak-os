#!/usr/bin/env python3
"""Offline tests for PIF profile validation and process-family matching."""
import unittest
import pif_service as pif

class PIFTests(unittest.TestCase):
    def test_browser_families(self):
        cases = {
            "chrome": "chromium",
            "brave": "chromium",
            "firefox": "firefox",
            "epiphany": "webkit",
        }
        for process, expected in cases.items():
            with self.subTest(process=process):
                self.assertEqual(pif.identify_process_name(process), expected)

    def test_unknown_process(self):
        self.assertEqual(pif.identify_process(None)["family"], "unknown")
        self.assertEqual(pif.identify_process_name("mystery-app"), "other")

    def test_default_profile(self):
        self.assertEqual(pif.DEFAULT["os_name"], "Pineapple OS")
        self.assertEqual(pif.DEFAULT["os_family"], "linux")
        self.assertEqual(pif.DEFAULT["platform_token"], "Linux")

if __name__ == "__main__":
    unittest.main()
