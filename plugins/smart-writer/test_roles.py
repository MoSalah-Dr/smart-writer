"""Role contract for the two reasoning levels and the Codex tool split."""
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    'sw_writer': ('gpt-6.3-astra', 'high'),
    'sw_reviewer': ('gpt-6.3-astra', 'high'),
    'sw_citation_finder': ('gpt-6.3-astra', 'medium'),
    'sw_citation_verifier': ('gpt-6.3-astra', 'medium'),
    'sw_abbreviation_checker': ('gpt-6.3-astra', 'medium'),
}


class RoleTests(unittest.TestCase):
    def test_role_contract(self):
        files = {f.stem: f for f in (ROOT / 'agents').glob('*.toml')}
        self.assertEqual(set(files), set(EXPECTED))
        workflow = (ROOT / 'skills/new-paper/SKILL.md').read_text(encoding='utf-8')
        for name, path in files.items():
            with self.subTest(name=name):
                role = tomllib.loads(path.read_text(encoding='utf-8'))
                self.assertEqual(role['name'], name)
                self.assertIn(name, workflow)
                self.assertEqual((role.get('model'), role.get('model_reasoning_effort')), EXPECTED[name])
                self.assertIs(role.get('features', {}).get('shell_tool', True), name == 'sw_citation_finder')
