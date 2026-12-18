#!/usr/bin/env python3
"""Fail-closed validation for downstream Chromium/ChromiumOS distribution profiles."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "integrations/downstream-engine-profiles.json"
EXPECTED = {
 "brave": ["brave_browser_oem", "bravium_browser_community", "braveos_oem", "braviumos_community"],
 "vanadium": ["vanadium_browser_oem", "vanadium_browser_community", "vanadiumos_oem", "vanadiumos_community"],
 "vivaldi": ["vivaldi_browser_oem", "vivaldium_browser_community", "vivaldios_oem", "vivaldiumos_community"],
 "edge": ["edge_browser_oem", "edgium_browser_community", "edgeos_oem", "edgiumos_community"],
 "kde-falkon": ["falkon_browser_oem", "falkonium_browser_community", "falkonos_oem", "falkoniumos_community"],
 "kde-angelfish": ["angelfish_browser_oem", "angelfishium_browser_community", "angelfishos_oem", "angelfishiumos_community"],
 "opera": ["opera_browser_oem", "operaium_browser_community", "operaos_oem", "operaiumos_community"],
 "opera-gx": ["operagx_browser_oem", "operagxium_browser_community", "operagxos_oem", "operagxiumos_community"],
}
EXPECTED_CLASSES = {
 "brave_browser_oem": ("Brave Browser", "browser", "OEM Product", "Chromium-Core"),
 "bravium_browser_community": ("Bravium Browser", "browser", "Community Product", "Chromium-Core"),
 "braveos_oem": ("BraveOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "braviumos_community": ("BraviumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "vanadium_browser_oem": ("Vanadium Browser", "browser", "OEM Product", "Chromium-Core"),
 "vanadium_browser_community": ("Vanadium Browser", "browser", "Community Product", "Chromium-Core"),
 "vanadiumos_oem": ("VanadiumOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "vanadiumos_community": ("VanadiumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "vivaldi_browser_oem": ("Vivaldi Browser", "browser", "OEM Product", "Chromium-Core"),
 "vivaldium_browser_community": ("Vivaldium Browser", "browser", "Community Product", "Chromium-Core"),
 "vivaldios_oem": ("VivaldiOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "vivaldiumos_community": ("VivaldiumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "edge_browser_oem": ("Edge Browser", "browser", "OEM Product", "Chromium-Core"),
 "edgium_browser_community": ("Edgium Browser", "browser", "Community Product", "Chromium-Core"),
 "edgeos_oem": ("EdgeOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "edgiumos_community": ("EdgiumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "falkon_browser_oem": ("Falkon Browser", "browser", "OEM Product", "Chromium-Core"),
 "falkonium_browser_community": ("Falkonium Browser", "browser", "Community Product", "Chromium-Core"),
 "falkonos_oem": ("FalkonOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "falkoniumos_community": ("FalkoniumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "angelfish_browser_oem": ("AngelFish Browser", "browser", "OEM Product", "Chromium-Core"),
 "angelfishium_browser_community": ("AngelFishium Browser", "browser", "Community Product", "Chromium-Core"),
 "angelfishos_oem": ("AngelFishOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "angelfishiumos_community": ("AngelFishiumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "opera_browser_oem": ("Opera Browser", "browser", "OEM Product", "Chromium-Core"),
 "operaium_browser_community": ("Operaium Browser", "browser", "Community Product", "Chromium-Core"),
 "operaos_oem": ("OperaOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "operaiumos_community": ("OperaiumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
 "operagx_browser_oem": ("OperaGX Browser", "browser", "OEM Product", "Chromium-Core"),
 "operagxium_browser_community": ("OperaGXium Browser", "browser", "Community Product", "Chromium-Core"),
 "operagxos_oem": ("OperaGXOS", "operating_system", "OEM Product", "ChromiumOS-Core"),
 "operagxiumos_community": ("OperaGXiumOS", "operating_system", "Community Product", "ChromiumOS-Core"),
}
FALSE_POLICIES = ("automatic_source_clone", "automatic_build", "automatic_install", "automatic_merge", "automatic_source_promotion", "automatic_brand_asset_reuse", "automatic_trademark_use", "automatic_signing", "automatic_firmware_flash", "automatic_device_mutation", "automatic_os_update_rollout", "automatic_release_publication")
TRUE_POLICIES = ("require_immutable_source_revision", "require_ancestry_and_patch_inventory", "require_license_review", "require_trademark_and_brand_asset_review", "require_security_review", "require_reproducible_build_qualification", "require_independent_browser_and_os_release_authority")
def validate(data):
 errors = []
 if data.get("name") != "downstream-browser-os-engine-profiles": errors.append("unexpected registry name")
 profiles = {p.get("id"): p for p in data.get("profiles", [])}
 if set(profiles) != set(EXPECTED_CLASSES): errors.append("profile IDs do not match the required 32-profile inventory")
 families = {f.get("id"): f for f in data.get("families", [])}
 if set(families) != set(EXPECTED): errors.append("family inventory must include Brave, Vanadium, Vivaldi, Edge, both KDE families, Opera and OperaGX")
 for family, ids in EXPECTED.items():
  item = families.get(family, {})
  if item.get("profiles") != ids: errors.append(family + ": family profile mapping/order mismatch")
  if item.get("template") is not (family == "brave"): errors.append(family + ": only Brave is the first reference template")
 for profile_id, expected in EXPECTED_CLASSES.items():
  p = profiles.get(profile_id)
  if not p: continue
  actual = (p.get("display_name"), p.get("product_kind"), p.get("product_class"), p.get("engine"))
  if actual != expected: errors.append(profile_id + ": display name, product kind/class or engine mismatch")
  expected_release = "chromium_browser_release_lifecycle" if expected[1] == "browser" else "chromiumos_release_lifecycle"
  if p.get("release_authority") != expected_release: errors.append(profile_id + ": release authority crosses browser/OS boundary")
  if expected[1] == "operating_system" and p.get("os_browser_dependency") != "consume_explicitly_pinned_qualified_browser_artifact": errors.append(profile_id + ": OS profile must consume only qualified pinned browser artifacts")
  if p.get("source_status") != "discovery_pending" or p.get("source_revision") is not None: errors.append(profile_id + ": unverified source state must remain pending/unpinned")
  if p.get("upstream_ancestry_verified") is not False: errors.append(profile_id + ": ancestry must remain unverified until audited")
  for field in ("license_review", "trademark_review", "security_review"):
   if p.get(field) != "pending": errors.append(profile_id + ": " + field + " must remain pending")
  if p.get("reproducible_build_qualification") != "not_started": errors.append(profile_id + ": build qualification cannot be presumed")
 policy = data.get('policy', {})
 for key in FALSE_POLICIES:
  if policy.get(key) is not False: errors.append("policy " + key + " must remain false")
 for key in TRUE_POLICIES:
  if policy.get(key) is not True: errors.append("policy " + key + " must remain true")
 engines = data.get("core_engines", {})
 if engines.get("chromium_browser_core", {}).get("display_name") != "Chromium-Core": errors.append("Chromium-Core identity missing")
 os_engine = engines.get("chromiumos_core", {})
 if os_engine.get("display_name") != "ChromiumOS-Core" or os_engine.get("browser_consumption") != "qualified_pinned_browser_artifact_only": errors.append("ChromiumOS-Core must consume qualified browser artifacts only")
 if data.get("qualification", {}).get("all_profiles_qualified") is not False: errors.append("registry cannot claim all profiles are qualified")
 return errors
def main():
 data = json.loads(DATA_PATH.read_text())
 errors = validate(data)
 if errors: raise SystemExit("\n".join("ERROR: " + e for e in errors))
 print("Downstream Browser/OS Engine Profile contract: valid")
 print("32 profiles / 8 families / Brave reference template; includes KDE, Opera and OperaGX families")
 print("Chromium-Core and ChromiumOS-Core release authorities remain independent")
 print("All source, legal, security and build qualification gates remain closed")
if __name__ == "__main__": main()
