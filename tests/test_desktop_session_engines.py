import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class DesktopSessionIntegrationTests(unittest.TestCase):
    def test_contract_validator(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validate-desktop-session-engines.py")],
            cwd=ROOT, capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_session_package_is_quarantined(self):
        import json
        data = json.loads((ROOT / "integrations/desktop-session-engines.json").read_text())
        projects = {item["id"]: item for item in data["repositories"]}
        self.assertIn("arbitrary passwords", " ".join(projects["chromeos-session"]["findings"]).lower())
        self.assertEqual(projects["chromeos-session"]["status"], "quarantined-security-findings")

    def test_no_pipeline_executes_installers(self):
        import json
        data = json.loads((ROOT / "integrations/desktop-session-engines.json").read_text())
        self.assertFalse(data["policy"]["run_upstream_installers"])
        self.assertFalse(data["policy"]["install_into_chromiumos_image"])
        self.assertFalse(data["policy"]["build_from_these_repositories"])

if __name__ == "__main__":
    unittest.main()
