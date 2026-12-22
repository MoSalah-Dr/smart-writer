import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class HookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='paper with spaces ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.paper = self.root / 'paper'
        self.paper.mkdir()
        (self.paper / 'draft.md').write_text('# Results\n\nFinding. ⚠️ DISPUTED: check.\n',encoding='utf8')

    def event(self, name, command=''):
        event = dict(hook_event_name=name, cwd=str(self.paper), tool_input=dict(command=command))
        hook = Path(__file__).resolve().parent / 'hooks/pipeline_hook.py'
        result = subprocess.run([sys.executable, hook], cwd=self.paper, input=json.dumps(event),
                                env=dict(os.environ, SMART_WRITER_BASE_DIR=str(self.root)),
                                capture_output=True, text=True, check=True)
        return json.loads(result.stdout or '{}').get('systemMessage', '')

    def test_setup(self):
        self.event('SessionStart')
        for folder in ('Papers Examples','My Papers Style'):
            path = self.root / folder / 'README.md'
            self.assertTrue(path.is_file())
            path.write_text('private')
        self.event('SessionStart')
        self.assertEqual(path.read_text(),'private')

    def test_edit(self):
        self.event('PostToolUse','*** Begin Patch\n*** Update File: draft.md\n*** End Patch')
        self.assertTrue((self.paper/'style-report.md').exists())

    def test_ignore(self):
        (self.paper/'notes.md').write_text('# Results\n')
        (self.root/'outside.md').write_text('# Results\n')
        self.event('PostToolUse','*** Add File: notes.md\n*** Update File: ../outside.md')
        self.assertFalse(list(self.root.rglob('style-report.md')))

    def test_stop(self):
        self.assertIn('DISPUTED',self.event('Stop'))


if __name__ == '__main__':
    unittest.main()
