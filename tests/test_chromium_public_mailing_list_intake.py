import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).parents[1] / "scripts" / "fetch-chromium-public-mailing-lists.py"
SPEC = importlib.util.spec_from_file_location("mailing_intake", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class ArchiveParserTests(unittest.TestCase):
    def test_extracts_only_matching_public_group_conversations(self):
        parser = MODULE.ArchiveParser("chromium-os-dev")
        parser.feed("""
          <a href="/a/chromium.org/g/chromium-os-dev/c/abc123"> Release notice </a>
          <a href="/a/chromium.org/g/chromium-dev/c/def456"> Wrong group </a>
          <a href="https://example.com/c/nope"> External </a>
        """)
        self.assertEqual(len(parser.items), 1)
        self.assertEqual(parser.items[0]["conversation_id"], "abc123")
        self.assertEqual(parser.items[0]["title"], "Release notice")

    def test_ignores_non_conversation_links(self):
        parser = MODULE.ArchiveParser("chromium-dev")
        parser.feed('<a href="/a/chromium.org/g/chromium-dev">Group home</a>')
        self.assertEqual(parser.items, [])

    def test_deduplication_key_is_canonical_url(self):
        parser = MODULE.ArchiveParser("chromium-dev")
        parser.feed("""
          <a href="/a/chromium.org/g/chromium-dev/c/id1?pli=1"> First </a>
          <a href="/a/chromium.org/g/chromium-dev/c/id1#latest"> First duplicate </a>
        """)
        unique = {item["url"]: item for item in parser.items}
        self.assertEqual(len(unique), 1)
        self.assertEqual(next(iter(unique)), "https://groups.google.com/a/chromium.org/g/chromium-dev/c/id1")

if __name__ == "__main__":
    unittest.main()
