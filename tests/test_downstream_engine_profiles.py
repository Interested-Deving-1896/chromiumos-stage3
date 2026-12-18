import importlib.util, json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("validate_downstream_engine_profiles", ROOT / "scripts" / "validate-downstream-engine-profiles.py")
validator = importlib.util.module_from_spec(spec); spec.loader.exec_module(validator)
class DownstreamEngineProfileTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.data = json.loads((ROOT / 'integrations/downstream-engine-profiles.json').read_text())
 def test_complete_twenty_four_profile_inventory(self):
  self.assertEqual(validator.validate(self.data), []); self.assertEqual(len(self.data['profiles']), 24)
 def test_brave_is_first_reference_template(self):
  families = {x['id']: x for x in self.data['families']}; self.assertTrue(families['brave']['template'])
  self.assertFalse(any(families[x]['template'] for x in ('vanadium', 'vivaldi', 'edge')))
 def test_browser_and_os_release_authorities_are_distinct(self):
  for p in self.data['profiles']:
   if p['product_kind'] == 'browser': self.assertEqual(p['engine'], 'Chromium-Core'); self.assertEqual(p['release_authority'], 'chromium_browser_release_lifecycle')
   else: self.assertEqual(p['engine'], 'ChromiumOS-Core'); self.assertEqual(p['release_authority'], 'chromiumos_release_lifecycle'); self.assertEqual(p['os_browser_dependency'], 'consume_explicitly_pinned_qualified_browser_artifact')
 def test_vanadium_names_are_intentionally_preserved(self):
  p = {x['id']: x for x in self.data['profiles']}; self.assertEqual(p['vanadium_browser_oem']['display_name'], 'Vanadium Browser'); self.assertEqual(p['vanadium_browser_community']['display_name'], 'Vanadium Browser'); self.assertEqual(p['vanadiumos_oem']['display_name'], 'VanadiumOS'); self.assertEqual(p['vanadiumos_community']['display_name'], 'VanadiumOS')
 def test_no_source_or_legal_qualification_is_assumed(self):
  for p in self.data['profiles']:
   self.assertEqual(p['source_status'], 'discovery_pending'); self.assertIsNone(p['source_revision']); self.assertEqual(p['license_review'], 'pending'); self.assertEqual(p['trademark_review'], 'pending'); self.assertEqual(p['security_review'], 'pending'); self.assertEqual(p['reproducible_build_qualification'], 'not_started')
 def test_validator_rejects_unsafe_automatic_actions(self):
  d = json.loads(json.dumps(self.data)); d['policy']['automatic_trademark_use'] = True; self.assertTrue(any('automatic_trademark_use' in e for e in validator.validate(d)))
 def test_validator_rejects_browser_os_authority_conflation(self):
  d = json.loads(json.dumps(self.data)); d['profiles'][0]['engine'] = 'ChromiumOS-Core'; self.assertTrue(any('brave_browser_oem' in e for e in validator.validate(d)))
 def test_validator_rejects_unqualified_os_browser_input(self):
  d = json.loads(json.dumps(self.data)); d['profiles'][2]['os_browser_dependency'] = 'latest_browser'; self.assertTrue(any('braveos_oem' in e for e in validator.validate(d)))
if __name__ == '__main__': unittest.main()
