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
        self.payload = json.loads(result.stdout or '{}')
        return self.payload.get('systemMessage', '')

    def test_read_only_policy(self):
        hook = Path(__file__).parent / 'hooks/pipeline_hook.py'
        for role in ['sw_reviewer','sw_citation_verifier','sw_abbreviation_checker','sw_writer',
                     'sw_citation_finder','other',None]:
            event = dict(hook_event_name='PreToolUse', agent_type=role, tool_name='apply_patch')
            output = subprocess.check_output([sys.executable,hook],input=json.dumps(event),text=True)
            if role in ('sw_reviewer','sw_citation_verifier','sw_abbreviation_checker'):
                self.assertEqual(json.loads(output)['hookSpecificOutput']['permissionDecision'],'deny')
            else:
                self.assertFalse(output.strip())

    def test_manifest_hook_contract(self):
        root = Path(__file__).resolve().parent
        manifest = json.loads((root/'plugin.json').read_text(encoding='utf-8'))
        # Legacy discovery requires no schema. Portable packages need explicit hook paths.
        self.assertNotIn('$schema', manifest)
        events = json.loads((root/'hooks/hooks.json').read_text(encoding='utf-8'))['hooks']
        self.assertEqual(set(events), {'SessionStart','PreToolUse','PostToolUse','Stop'})
        for groups in events.values():
            handler = groups[0]['hooks'][0]
            self.assertIn('pipeline_hook.py',handler['commandWindows'])
            self.assertEqual(handler['command'], events['SessionStart'][0]['hooks'][0]['command'])

    @unittest.skipUnless(os.name == 'posix', 'POSIX command fallback')
    def test_python_path_fallback(self):
        root = Path(__file__).resolve().parent
        events = json.loads((root/'hooks/hooks.json').read_text(encoding='utf-8'))['hooks']
        command = events['PreToolUse'][0]['hooks'][0]['command']
        for name in ['python3','python']:
            folder = self.root/name
            folder.mkdir()
            (folder/name).symlink_to(sys.executable)
            event = dict(hook_event_name='PreToolUse',agent_type='sw_reviewer',tool_name='apply_patch')
            response = subprocess.check_output(['/bin/sh','-c',command],cwd=self.paper,text=True,
                env=dict(os.environ,PATH=str(folder),PLUGIN_ROOT=str(root)),input=json.dumps(event))
            self.assertEqual(json.loads(response)['hookSpecificOutput']['permissionDecision'],'deny')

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
        self.assertEqual(self.payload['hookSpecificOutput']['hookEventName'], 'PostToolUse')

    def test_ignore(self):
        (self.paper/'notes.md').write_text('# Results\n')
        (self.root/'outside.md').write_text('# Results\n')
        self.event('PostToolUse','*** Add File: notes.md\n*** Update File: ../outside.md')
        self.assertFalse(list(self.root.rglob('style-report.md')))

    def test_stop(self):
        self.assertIn('DISPUTED',self.event('Stop'))


    def test_samples_and_reports_excluded(self):
        for name in ('Papers Examples','My Papers Style','paragraph-reports'):
            folder = self.paper/name
            folder.mkdir()
            (folder/'sample.md').write_text('# Results\nText.')
            self.event('PostToolUse',f'*** Update File: {name}/sample.md')
            self.assertFalse((folder/'style-report.md').exists())

    def test_long_manuscript(self):
        (self.paper/'draft.md').write_text('# Results\n'+'word '*42000+'\n⚠️ DISPUTED: late',encoding='utf8')
        self.assertIn('DISPUTED',self.event('Stop'))

    def test_legacy(self):
        (self.root/'papers examples').mkdir()
        (self.root/'papers examples'/'original.txt').write_text('old')
        (self.root/'style-examples').mkdir()
        (self.root/'style-examples'/'sample.txt').write_text('older')
        self.assertIn('style-examples',self.event('SessionStart'))
        self.assertEqual((self.root/'Papers Examples'/'original.txt').read_text(),'old')


if __name__ == '__main__':
    unittest.main()
