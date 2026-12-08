import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "validate_browser_platform_engines",
    ROOT / "scripts" / "validate-browser-platform-engines.py",
)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class BrowserPlatformEnginesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = json.loads((ROOT / "integrations/browser-platform-engines.json").read_text())
        cls.lacros = json.loads((ROOT / "integrations/lacros-lifecycle.json").read_text())

    def test_repository_inventory_and_pins(self):
        self.assertEqual(validator.validate(self.registry, self.lacros), [])

    def test_firmware_and_kernel_sources_stay_quarantined(self):
        repos = {item["id"]: item for item in self.registry["repositories"]}
        self.assertIn("quarantine", repos["cros-firmware-builder"]["status"])
        self.assertIn("quarantine", repos["linux-chromeos-kernel"]["status"])

    def test_autostart_is_not_deployable(self):
        repo = next(x for x in self.registry["repositories"] if x["id"] == "chromeos-autostart")
        self.assertEqual(repo["status"], "security-quarantine-no-deployment")
        self.assertIn("installing or enabling the extension", repo["prohibited_use"])

    def test_no_automatic_mutation_or_execution(self):
        for key, value in self.registry["policy"].items():
            if key.startswith("automatic_") or key == "device_mutation":
                self.assertIs(value, False, key)

    def test_lacros_is_not_supported_or_enabled(self):
        self.assertEqual(self.lacros["status"], "deprecated-discontinued-unsupported")
        self.assertFalse(self.lacros["policy"]["enable_lacros"])
        self.assertFalse(self.lacros["policy"]["deploy_lacros"])
        self.assertTrue(self.lacros["policy"]["preserve_native_ash_chrome_path"])


if __name__ == "__main__":
    unittest.main()
