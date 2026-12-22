import json
from pathlib import Path
import tempfile
import unittest
from review import packet, validate, record
from verify_refs import pubmed_first, first_author_family, author_matches


class ReviewTests(unittest.TestCase):
    def test_group(self):
        group = {'name':'RECOVERY Collaborative Group','authtype':'CollectiveName'}
        person = {'name':'Horby P','authtype':'Author'}
        self.assertEqual(pubmed_first([group,person]), group['name'])
        self.assertEqual(pubmed_first([person,group]), 'Horby')
        self.assertEqual(first_author_family('{Drug and Safety Group} and Smith, I'), 'Drug and Safety Group')
        self.assertTrue(author_matches(group['name'], 'The '+group['name'], True))
        self.assertFalse(author_matches('Li', 'Lim', False))
        self.assertFalse(author_matches('RECOVERY', group['name'], True))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.paper = Path(tmp.name)
        self.draft = b'First [@A; @B]. Second [@A].'
        self.bib = b'@article{A,pmid={1}}\n@article{B,pmid={2}}'
        self.data = packet(self.draft, self.bib)
        self.data.update(reviewer='test', coverage_checked=True)
        for row in self.data['citations']:
            row.update(verdict='SUPPORTS', location='Table 1', reason='fixture')
        self.meta = dict(bib_sha256=self.data['bib_sha256'], results=[['A','PASS'],['B','PASS']])

    def check(self):
        for file, obj in [('verify-report', self.meta),('citation-review', self.data)]:
            (self.paper/(file+'.json')).write_text(json.dumps(obj), encoding='utf8')
        validate(self.draft, self.bib, self.paper)

    def test_record(self):
        self.check()
        (self.paper/'review-request.json').write_text(json.dumps(packet(self.draft,self.bib)))
        for row in self.data['citations']:
            row.pop('context')
        record(self.draft,self.bib,self.paper,self.data)
        validate(self.draft,self.bib,self.paper)
        self.data['citations'][0]['verdict']='DOES NOT SUPPORT'
        record(self.draft,self.bib,self.paper,self.data)
        self.assertRaises(ValueError,validate,self.draft,self.bib,self.paper)
        self.data['draft_sha256']='stale'
        self.assertRaises(ValueError,record,self.draft,self.bib,self.paper,self.data)
        self.assertRaises(ValueError,record,self.draft+b' edit',self.bib,self.paper,self.data)

    def test_repeated(self):
        self.assertEqual([row['key'] for row in self.data['citations']],['A','B','A'])
        self.check()
        self.data['citations'].pop()
        self.assertRaises(ValueError,self.check)

    def test_bad_metadata(self):
        for status in ['FAIL','WARN']:
            self.meta['results'][1][1] = status
            self.assertRaises(ValueError,self.check)

    def test_verdict(self):
        for verdict in ['PARTIAL','DOES NOT SUPPORT','UNCHECKED','']:
            self.data['citations'][2]['verdict'] = verdict
            self.assertRaises(ValueError,self.check)

    def test_edit(self):
        self.draft += b' Extra claim.'
        self.assertRaisesRegex(ValueError,'stale', self.check)

    def test_bib_change(self):
        self.bib = self.bib.replace(b'{1}',b'{3}')
        self.assertRaises(ValueError,self.check)

    def test_marker(self):
        self.draft += b' DISPUTED'
        self.assertRaisesRegex(ValueError,'Unresolved', self.check)

    def test_disputed_in_prose(self):
        from review import OPEN
        self.assertIsNone(OPEN.search("The effect remains disputed in the literature."))
        for marker in ("DISPUTED", "⚠️ disputed", "Disputed: check source", "NO-SOURCE"):
            self.assertIsNotNone(OPEN.search(marker))

    def test_missing(self):
        self.assertRaises(ValueError,validate,self.draft,self.bib,self.paper)
        self.assertRaises(ValueError,packet,b'[@Missing]',self.bib)

    def test_reason(self):
        self.data['citations'][0]['reason'] = ' '
        self.assertRaises(ValueError,self.check)

    def test_coverage(self):
        self.data['coverage_checked'] = False
        self.assertRaises(ValueError,self.check)


if __name__ == '__main__':
    unittest.main()
