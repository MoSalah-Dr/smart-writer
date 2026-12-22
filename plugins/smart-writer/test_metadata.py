"""Reproducible source checks using synthetic, local PubMed and Crossref responses."""
import unittest
import review  # load the same script directory as the CLI
from verify_refs import check_entry, DOI_HANDLE, EUTILS


class Registry:
    def __init__(self):
        self.pm = dict(title='Drug study: long secondary title', pubdate='2026',
                       authors=[dict(authtype='CollectiveName', name='Study Group')],
                       fulljournalname='Journal', articleids=[dict(idtype='doi',value='10.9999/test')])
        self.cr = dict(title=['Drug study'],subtitle=['long secondary title'],
                       author=[dict(name='The Study Group')], DOI='10.9999/test',
                       issued={'date-parts':[[2026]]}, **{'container-title':['Journal']})

    def get_json(self,url):
        if url.startswith(DOI_HANDLE):
            return 200, {'responseCode':1}
        if url.startswith(EUTILS):
            if 'esearch' in url:
                return 0, None
            return 200, {'result':{'123':self.pm}}
        if '?rows=' in url:
            return 200, {'message': {'items':[]}}
        return 200, {'message': self.cr}


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.net = Registry()
        self.f = dict(title=self.net.pm['title'], author='{Study Group}', journal='Journal',
                      year='2026', pmid='123', doi='10.9999/test')

    def result(self):
        return check_entry('Key', 'article', self.f, self.net)

    def test_subtitle_and_group(self):
        self.assertEqual(self.result().status,'PASS')

    def test_missing_fields(self):
        for k in ('title','year','journal','author'):
            val = self.f.pop(k)
            self.assertEqual(self.result().status,'WARN', k)
            self.f[k] = val

    def test_missing_evidence(self):
        self.net.pm['authors'] = []
        self.net.cr['author'] = []
        self.assertEqual(self.result().status,'WARN')

    def test_wrong_identity(self):
        self.net.cr['DOI']='10.9999/other'
        self.assertEqual(self.result().status,'FAIL')
        self.net.cr['DOI']=self.f['doi']
        self.net.pm['articleids'][0]['value']='10.9999/other'
        self.assertEqual(self.result().status,'FAIL')

    def test_bad_identifier(self):
        self.f['pmid']='123, 456'
        self.assertEqual(self.result().status,'FAIL')

    def test_failed_request(self):
        del self.f['pmid']
        self.assertIn('indexing status unknown', str(self.result().reasons))

    def test_retraction(self):
        self.net.pm['pubtype']=['Retracted Publication']
        self.assertEqual(self.result().status,'FAIL')

    def test_long_key_series(self):
        from fetch_bib import next_key
        import string
        self.assertEqual(next_key('K',{'K'+x for x in string.ascii_lowercase}),'Kaa')

    def test_reject_mismatched_pmid(self):
        from fetch_bib import fetch_pubmed
        self.net.get = lambda *_: (200, b'<Set><PubmedArticle><MedlineCitation><PMID>2</PMID></MedlineCitation></PubmedArticle></Set>')
        rec, err = fetch_pubmed('123', self.net)
        self.assertIsNone(rec)
        self.assertIn('different PMID', err)

    def test_crossref_subtitle(self):
        from fetch_bib import fetch_crossref
        rec, err = fetch_crossref(self.f['doi'],self.net)
        self.assertIsNone(err)
        self.assertEqual(rec['title'],self.f['title'])
