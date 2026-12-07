#!/usr/bin/env python3
"""Validate the Penguins-Eggs ChromiumOS assimilation contract."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
contract = root / "integrations/penguins-eggs/chromiumos-capabilities.json"
doc = root / "docs/penguins-eggs-chromiumos-assimilation.md"
probe = root / "scripts/chromiumos-capabilities.sh"
probe_tests = root / "tests/test_chromiumos_capabilities.py"


def require(ok, msg):
    if not ok:
        raise SystemExit("FAIL: " + msg)


data = json.loads(contract.read_text(encoding="utf-8"))
require(data.get("schema_version") == 1, "schema version")
require(data.get("destination") == "chromiumos-stage3", "destination")
require(data.get("status") == "design-imported-runtime-gated", "activation status")
require(set(data.get("architecture", [])) == {"amd64", "i386", "arm64", "riscv64"}, "architecture inventory")
caps = data.get("capabilities", {})
for name in ("package_management", "dm_verity", "cros_image", "browser_flavours", "gentoo_packaging", "chromiumos_packaging", "documentation"):
    require(name in caps, "missing capability " + name)
require(caps["cros_image"].get("automatic_mutation") is False, "image mutation enabled")
require(caps["browser_flavours"].get("automatic_download") is False, "browser download enabled")
require(caps["browser_flavours"].get("automatic_build") is False, "browser build enabled")
require(all(p.is_file() for p in (contract, doc, probe, probe_tests)), "assimilation or fixture-test file missing")
text = doc.read_text(encoding="utf-8").lower()
for phrase in ("development vboot keys", "a/b", "none of that image-writing/signing code is imported or run"):
    require(phrase in text, "missing safety statement " + phrase)
script = probe.read_text(encoding="utf-8")
for forbidden in ("emerge --", "crew install", "dd if=", "mount ", "umount ", "futility vbutil_kernel"):
    require(forbidden not in script, "mutating operation in read-only probe: " + forbidden)
require('CHROMEOS_STAGE3_ROOT' in script, "fixture root support missing")
require('json.loads(result.stdout)' in probe_tests.read_text(encoding="utf-8"), "probe JSON runtime test missing")
print("PASS: Penguins-Eggs ChromiumOS assimilation contract and read-only probe")
