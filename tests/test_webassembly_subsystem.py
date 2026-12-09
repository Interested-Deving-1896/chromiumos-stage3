#!/usr/bin/env python3
"""Tests for the Stage3 WebAssembly subsystem policy."""
import json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REGISTRY=ROOT/"integrations/webassembly-subsystem.json"
SCHEMA=ROOT/"schemas/webassembly-subsystem.schema.json"
VALIDATOR=ROOT/"scripts/validate-webassembly-subsystem.py"
class WebAssemblySubsystemTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.data=json.loads(REGISTRY.read_text(encoding="utf-8"))
 def test_validator_passes(self):
  r=subprocess.run([sys.executable,str(VALIDATOR)],capture_output=True,text=True,check=False)
  self.assertEqual(r.returncode,0,r.stderr); self.assertIn("repository classifications",r.stdout)
 def test_chromium_v8_is_browser_authority(self):
  a=self.data["authority"]; self.assertEqual(a["browser_wasm_runtime"],"Chromium-source-graph-V8-WebAssembly-implementation")
  self.assertFalse(a["independent_browser_runtime_replacement_allowed"])
 def test_unreviewed_host_capabilities_are_denied(self):
  a=self.data["authority"]
  for key in ("network_access_by_default","host_filesystem_access_by_default","automatic_runtime"): self.assertFalse(a[key])
 def test_unverified_repositories_stay_quarantined(self):
  repos={r[0]:r for r in self.data["repositories"]}
  for name in ("wasi-fs-access","wasm-git","libcurl.js"): self.assertEqual(repos[name][2],"quarantined")
  self.assertEqual(repos["typescript-types-only-wasm-runtime"][2],"research-only")
 def test_optional_runtime_and_compiler_boundaries(self):
  self.assertTrue(self.data["optional_runtime_policy"]["must_not_replace_chromium_browser_runtime"])
  self.assertTrue(self.data["compiler_and_tooling_policy"]["must_not_change_chromium_browser_toolchain"])
 def test_schema_and_inventory(self):
  s=json.loads(SCHEMA.read_text(encoding="utf-8"))
  self.assertEqual(s["$schema"],"https://json-schema.org/draft/2020-12/schema")
  self.assertGreaterEqual(len(self.data["repositories"]),15)
if __name__=="__main__": unittest.main()
