"""Offline regression checks. The integration run is separate and uses live Codex."""
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from astra import write, digest
import automatic as auto
from verify_refs import transient, Result
from workflow import save_report, audit_digest, REPORT_HEADINGS
from review import packet, record, validate


class AutoTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.paper=p=Path(temp.name)
        self.raw=b"Finding [@A]."
        self.bib=b"@article{A,pmid={1}}"
        (p/"draft.md").write_bytes(self.raw)
        (p/"references.bib").write_bytes(self.bib)
        req=packet(self.raw,self.bib)
        write(p/"review-request.json",req)
        write(p/"verify-report.json",dict(results=[["A","PASS"]],bib_sha256=digest(self.bib)))
        req.update(reviewer="test",coverage_checked=True)
        req["citations"][0].update(verdict="SUPPORTS",location="abstract",reason="test")
        write(p/"verdicts.json",req)
        record(self.raw,self.bib,p,req)
        self.text=("\n".join(REPORT_HEADINGS["reviewer"])+"\n"+auto.DONE).replace(
            "# Review","# Review\n- Verdict: accept\n- MAJOR: 0 · MINOR: 0").replace(
            "## To be marked DISPUTED","## To be marked DISPUTED\nNone.")

    def save(self,text):
        save_report(self.paper,"reviewer",audit_digest(self.paper),text)

    def test_peer_accept_preserves_verified_record(self):
        self.save(self.text)
        validate(self.raw,self.bib,self.paper)
        self.assertTrue((self.paper/"verdicts.json").is_file())

    def test_nonapproval_invalidates(self):
        self.save(self.text.replace("accept","major revision"))
        self.assertFalse((self.paper/"citation-review.json").exists())

    def test_disputed_invalidates(self):
        self.save(self.text.replace("None.","A contradicted claim."))
        self.assertFalse((self.paper/"citation-review.json").exists())

    def test_stale_accept_invalidates(self):
        (self.paper/"draft.md").write_bytes(self.raw+b"Changed.")
        self.save(self.text)
        self.assertFalse((self.paper/"citation-review.json").exists())

    def test_occurrence_order(self):
        self.assertEqual(auto.ordered([dict(id=2),dict(id=1)],2)[0]["id"],1)
        for ids in [[1,1],[2],[1,3],[1,2,3]]:
            self.assertRaises(ValueError,auto.ordered,[dict(id=i) for i in ids],2)

    def test_retraction_never_retried_as_temporary(self):
        r=Result("A")
        r.add("WARN","Crossref lookup failed (HTTP 429)")
        self.assertTrue(transient(r))
        r.add("WARN","correction published")
        self.assertFalse(transient(r))
        r.add("FAIL","RETRACTED")
        self.assertFalse(transient(r))

    def test_model_markup_rejected(self):
        for text in ["[@MadeUp]","A\n# Methods","⚠️ DISPUTED","https://example.org","![](file:///secret)"]:
            self.assertRaises(ValueError,auto.plain,text)

    def test_duplicate_source(self):
        article=dict(sections=[dict(paragraphs=[dict(pmid="1",text="Test.")]*2)])
        self.assertRaises(ValueError,auto.flatten,article,dict(A=dict(pmid="1"),B=dict(pmid="2")))

    def test_incomplete_support(self):
        req=packet(self.raw,self.bib)
        with patch("automatic.run_role",return_value=dict(coverage_checked=False,uncovered=[],
                  citations=[dict(id=1,verdict="UNCHECKED",location="Abstract",reason="Missing")])):
            answer,report,issues=auto.verify(self.paper,{},req,self.raw.decode())
            self.assertTrue(issues)
            self.assertIn("UNCHECKED",report)
            self.assertFalse(answer["coverage_checked"])

    def test_invalid_identifiers(self):
        write(self.paper/"notes.md","question")
        for data in ["1 1","-1","0","123@evil","1/2"]:
            write(self.paper/"ids.txt",data)
            self.assertRaises(ValueError,auto.get_inputs,self.paper)

    def test_process_lock(self):
        write(self.paper/"ids.txt","1")
        write(self.paper/"notes.md","brief")
        run=self.paper/"auto-run"
        run.mkdir()
        write(run/".running","active")
        with patch("automatic.shutil.which",return_value="pandoc"):
            self.assertRaises(FileExistsError,auto.main,self.paper,0,["vancouver"])
        self.assertEqual(auto.read(run/".running"),"active")

    def test_preserve_author_folder(self):
        write(self.paper/"ids.txt","1")
        write(self.paper/"notes.md","brief")
        run=self.paper/"auto-run"
        run.mkdir()
        write(run/"unrelated","mine")
        with patch("automatic.shutil.which",return_value="pandoc"):
            self.assertRaises(ValueError,auto.main,self.paper,0,["vancouver"])
        self.assertEqual(auto.read(run/"unrelated"),"mine")
        self.assertEqual((self.paper/"draft.md").read_bytes(),self.raw)

    def test_lossless_resume(self):
        write(self.paper/"ids.txt","1")
        write(self.paper/"notes.md","brief")
        def fake(paper,folder,*args):
            stage=folder/"round-1"
            stage.mkdir()
            write(stage/"ok","success")
            return dict(status="complete",folder=stage.name)
        with patch("automatic.shutil.which",return_value="pandoc"), patch("automatic.build",side_effect=fake) as calls:
            auto.main(self.paper,0,["vancouver"])
            auto.main(self.paper,0,["vancouver"])
            self.assertEqual(calls.call_count,1)
            write(self.paper/"auto-run/round-1/ok","changed")
            self.assertRaises(ValueError,auto.main,self.paper,0,["vancouver"])

    def test_public_query_does_not_send_private_brief(self):
        from io import BytesIO
        write(self.paper/"notes.md","PRIVATE BRIEF")
        write(self.paper/"query.txt","cardiorenal[title]")
        payload=b'{"esearchresult":{"idlist":["4","8"],"count":"47"}}'
        with patch("urllib.request.urlopen",return_value=BytesIO(payload)) as lookup, patch("automatic.time.sleep"):
            auto.search_pubmed(self.paper,2)
            url=lookup.call_args.args[0]
            self.assertIn("cardiorenal",url)
            self.assertNotIn("PRIVATE",url)
            self.assertEqual(auto.get_inputs(self.paper)[1],["4","8"])

    def test_guard_rejects_synthetic_symlink_without_os_privileges(self):
        import stat
        from types import SimpleNamespace
        with patch.object(Path,"lstat",return_value=SimpleNamespace(st_mode=stat.S_IFLNK)):
            self.assertRaisesRegex(ValueError,"linked inputs",audit_digest,self.paper)

    def test_native_windows_hook_command(self):
        import subprocess
        import sys
        hooks=json.loads(auto.read(auto.ROOT/"hooks/hooks.json"))["hooks"]
        command=hooks["PreToolUse"][0]["hooks"][0]["commandWindows"]
        self.assertEqual(command,'python -I "$'+'{PLUGIN_ROOT}/hooks/pipeline_hook.py"')
        result=subprocess.run([sys.executable,"-I",str(auto.ROOT/"hooks/pipeline_hook.py")],
            input=json.dumps(dict(hook_event_name="PreToolUse",tool_name="apply_patch",
            agent_type="sw_citation_verifier",cwd=str(self.paper))),text=True,capture_output=True)
        self.assertIn("deny",result.stdout)


    def test_search_log_follows_the_correct_ids(self):
        write(self.paper/"pubmed-search.json",dict(selected=["1"],hits=1))
        write(self.paper/"selection.md","A purposive sample.")
        result=auto.selection_log(self.paper,["1"])
        self.assertEqual(result["search"]["hits"],1)
        self.assertEqual(result["author_selection_notes"],"A purposive sample.")
        self.assertRaises(ValueError,auto.selection_log,self.paper,["2"])

    def test_source_coverage_includes_selection_provenance(self):
        req=packet(self.raw,self.bib)
        result=dict(coverage_checked=True,uncovered=[],citations=[
            dict(id=1,verdict="SUPPORTS",location="Abstract",reason="Example")])
        with patch("automatic.run_role",return_value=result) as role:
            answer,report,issues=auto.verify(self.paper,{},req,self.raw.decode(),{"search":"sample selection"})
            self.assertFalse(issues)
            self.assertEqual(role.call_args.args[3]["host_selection_log"]["search"],"sample selection")


    def test_new_selection_resumes_stopped_review_only(self):
        write(self.paper/"ids.txt","1")
        write(self.paper/"notes.md","brief")
        def build(*args):
            raise RuntimeError("verification stopped")
        with patch("automatic.shutil.which",return_value="pandoc"), patch("automatic.build",side_effect=build) as calls:
            self.assertRaises(RuntimeError,auto.main,self.paper,0,["vancouver"])
            write(self.paper/"selection.md","Selection record")
            self.assertRaises(RuntimeError,auto.main,self.paper,0,["vancouver"])
            self.assertEqual(calls.call_count,2)
            self.assertEqual(len(list((self.paper/"auto-run").glob("previous-*.json"))),1)
            write(self.paper/"notes.md","changed")
            self.assertRaises(ValueError,auto.main,self.paper,0,["vancouver"])
            self.assertEqual(calls.call_count,2)

    def test_completed_review_is_not_reopened(self):
        write(self.paper/"ids.txt","1")
        write(self.paper/"notes.md","brief")
        def finish(paper,folder,*args):
            stage=folder/"round-1"
            stage.mkdir()
            return dict(status="complete",folder=stage.name)
        with patch("automatic.shutil.which",return_value="pandoc"), patch("automatic.build",side_effect=finish) as calls:
            auto.main(self.paper,0,["vancouver"])
            write(self.paper/"selection.md","added")
            self.assertRaises(ValueError,auto.main,self.paper,0,["vancouver"])
            self.assertEqual(calls.call_count,1)

    def test_reviewer_and_editor_receive_selection_log(self):
        log={"author_selection_notes":"A purposive sample."}
        article={"title":"Original","sections":[{"paragraphs":[{"text":"A.","pmid":"1"}]}]}
        with patch("automatic.run_role",side_effect=[
            dict(issues=[]),dict(accept=True,sound="OK",major=[],minor=[],disputed=[],dismissed="None"),
            dict(edits=[dict(path="/title",text="Revised")])]) as role:
            auto.assess(self.paper,"Manuscript","Audit","Style","Brief",log)
            auto.edit(self.paper,article,{"A":{"pmid":"1"}},["Improve title"],log)
            self.assertEqual(role.call_args_list[1].args[3]["host_selection_log"],log)
            self.assertEqual(role.call_args_list[2].args[3]["host_selection_log"],log)

    def test_explicit_retry_keeps_last_draft_but_not_old_approval(self):
        write(self.paper/"ids.txt","1")
        write(self.paper/"notes.md","brief")
        def stop(paper,folder,*args):
            stage=folder/"round-1"
            stage.mkdir()
            write(stage/"article.json",{"title":"Latest"})
            write(stage/"issues.json",["Correct wording"])
            raise RuntimeError("stopped")
        with patch("automatic.shutil.which",return_value="pandoc"), patch("automatic.build",side_effect=stop):
            for _ in range(2):
                self.assertRaises(RuntimeError,auto.main,self.paper,0,["vancouver"])
        run=self.paper/"auto-run"
        old=json.loads(auto.read(run/"revision-input.json"))
        self.assertEqual(old["article"]["title"],"Latest")
        self.assertEqual(old["issues"],["Correct wording"])
        self.assertNotIn("approval",old)
        self.assertEqual(len(list(run.glob("attempt-*"))),1)
