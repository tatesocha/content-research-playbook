"""Fictional structural depth receipts through the real editorial CLI callback."""
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("depth_editorial",ROOT/"scripts/check_editorial_evidence.py")
check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
FIXTURE=json.loads((ROOT/"tests/fixtures/editorial-evidence-positive.json").read_text())

def add(m):
    plan={"author":"writer","baseline":{"ref":"fictional comparable guide","sha256":"b"*64,"comparability":"same decision and audience"},"outputs":[]}
    actual={"reviewer":"independent reader","outputs":[]}
    for output in m["outputs"]:
        if output["mode"]!="FULL":continue
        rows=[dict(id="BODY",role="SUBSTANTIVE",objective="Decide what to verify",takeaway="Check a known worked example",value_kind="WORKED_EXAMPLE",pages=["PAGE2"],block_ids=["B1","CAP1"],exception_reason=None),
              dict(id="COVER",role="COVER",objective="Identify report",takeaway="Title and provenance",value_kind=None,pages=["PAGE1"],block_ids=["H1"],exception_reason="Intentional sparse cover"),
              dict(id="APPENDIX",role="APPENDIX",objective="Find source note",takeaway="Exact supporting reference",value_kind=None,pages=["PAGE3"],block_ids=["FT1"],exception_reason="Intentional sparse source index")]
        plan["outputs"].append(dict(id=output["id"],publication_size="fictional intended page/band size",pages=["PAGE1","PAGE2","PAGE3"],sections=rows))
        actual["outputs"].append(dict(id=output["id"],artifact_sha256=output["artifact_sha256"],publication_size="fictional intended page/band size",baseline_disposition="PRESERVED",baseline_observation="fictional comparison",approval_ref=None,
            pages=[dict(id="PAGE1",capture_ref="fixture",word_count=5,pacing_ok=True,break_observation="cover"),dict(id="PAGE2",capture_ref="fixture",word_count=26,pacing_ok=True,break_observation="worked example fits"),dict(id="PAGE3",capture_ref="fixture",word_count=None,pacing_ok=True,break_observation="reference appendix")],
            sections=[dict(id=x["id"],pages=x["pages"][:],block_ids=x["block_ids"][:],observation="fictional rendered detail",evidence_ref="fixture",takeaway_supported=True,non_repetitive=True, contribution_substantive=True if x["role"]=="SUBSTANTIVE" else None,sparse_exception_resolved=None if x["role"]=="SUBSTANTIVE" else True) for x in rows]))
        if output["format"]=="PDF":
            plan["outputs"][-1]["pdf_layout"]=dict(cover_palette_ref="fictional approved palette",tables=[],product_visuals=[])
            actual["outputs"][-1]["pdf_layout"]=dict(inventory_checked=True,palette_checked=True,type_and_content_preserved=True,tables=[],product_visuals=[],cover_renders=[
                dict(id="PAGE1",compositing_mismatch=False,viewer_disagreed=False,background_treatment="NATIVE",
                     background_only=None,opaque_rgb_verified=None,text_selectable=True,
                     renderers=[dict(id="ENGINE1",engine="fictional engine A",version="1",capture_ref="fictional final cover A",palette_matches=True),
                                dict(id="ENGINE2",engine="fictional engine B",version="1",capture_ref="fictional final cover B",palette_matches=True)],
                     intended_viewer=dict(status="UNAVAILABLE",environment="fictional intended viewer",evidence_ref="fixture does not have actual viewer access",palette_matches=None))])
    m["plan"]["publication_depth"]=plan;m["publication_depth"]=actual

class Depth(unittest.TestCase):
    def cli(self,mutate=lambda m:None,*,flag=True,present=True,wrong_pin=False):
        m=copy.deepcopy(FIXTURE)
        if present:add(m)
        mutate(m);raw=json.dumps(m).encode();pin="0"*64 if wrong_pin else check.canonical_hash(m["plan"])
        out=io.StringIO()
        with patch.object(Path,"open",lambda path,*a,**kw:io.BytesIO(raw)),redirect_stdout(out):
            code=check.main(["fiction.json","--expected-plan-sha256",pin]+(["--publication-depth"] if flag else []))
        return code,json.loads(out.getvalue())
    def hold(self,result):
        self.assertEqual(result[0],2,result);self.assertEqual(result[1]["status"],"HOLD")
    def test_concise_deliberate_cover_appendix_and_legacy(self):
        self.assertEqual(self.cli()[0],0)
        self.assertEqual(self.cli(present=False,flag=False)[0],0)
        self.hold(self.cli(present=False))
        # Count is descriptive only, so a concise or wordless well-reviewed exhibit remains valid.
        self.assertEqual(self.cli(lambda m:m["publication_depth"]["outputs"][0]["pages"][1].update(word_count=1))[0],0)
    def test_substantive_reader_value_no_filler(self):
        for key,bad in (("takeaway_supported",False),("contribution_substantive",False),("non_repetitive",False),("observation",""),("evidence_ref","")):
            with self.subTest(key=key):self.hold(self.cli(lambda m:m["publication_depth"]["outputs"][0]["sections"][0].update({key:bad})))
        for key,bad in (("objective",""),("takeaway",""),("value_kind",None)):
            with self.subTest(key=key):self.hold(self.cli(lambda m:m["plan"]["publication_depth"]["outputs"][0]["sections"][0].update({key:bad})))
        def repeated(m):
            p=m["plan"]["publication_depth"]["outputs"][0]["sections"]
            p[1].update(role="SUBSTANTIVE",takeaway=p[0]["takeaway"],value_kind="EVIDENCE",exception_reason=None)
            r=m["publication_depth"]["outputs"][0]["sections"][1];r.update(contribution_substantive=True,sparse_exception_resolved=None)
        self.hold(self.cli(repeated))
        def heading_only(m):
            p=m["plan"]["publication_depth"]["outputs"][0]["sections"];p[0]["block_ids"]=["H1"];p[1]["block_ids"]=["B1","CAP1"]
            r=m["publication_depth"]["outputs"][0]["sections"];r[0]["block_ids"]=["H1"];r[1]["block_ids"]=["B1","CAP1"]
        self.hold(self.cli(heading_only))
    def test_page_and_section_exact_coverage(self):
        data=[
            lambda m:m["publication_depth"]["outputs"][0]["pages"][1].update(pacing_ok=False),
            lambda m:m["publication_depth"]["outputs"][0]["pages"].pop(),
            lambda m:m["plan"]["publication_depth"]["outputs"][0]["pages"].append("PAGE4"),
            lambda m:m["publication_depth"]["outputs"][0]["sections"].pop(),
            lambda m:m["plan"]["publication_depth"]["outputs"][0]["sections"][0]["block_ids"].pop(),
            lambda m:m["publication_depth"]["outputs"][0]["sections"][0].update(pages=["PAGE1"]),
            lambda m:m["publication_depth"]["outputs"][0]["pages"][0].update(capture_ref=""),
            lambda m:m["publication_depth"]["outputs"][0].update(publication_size="different size"),
            lambda m:m["publication_depth"]["outputs"][0].update(artifact_sha256="c"*64),
            lambda m:m["publication_depth"]["outputs"].pop(),
        ]
        for i,fn in enumerate(data):
            with self.subTest(i=i):self.hold(self.cli(fn))
    def test_exceptions_and_regression(self):
        self.hold(self.cli(lambda m:m["plan"]["publication_depth"]["outputs"][0]["sections"][1].update(exception_reason="")))
        self.hold(self.cli(lambda m:m["publication_depth"]["outputs"][0]["sections"][2].update(sparse_exception_resolved=False)))
        self.hold(self.cli(lambda m:m["publication_depth"]["outputs"][0].update(baseline_disposition="REGRESSION")))
        self.hold(self.cli(lambda m:m["publication_depth"]["outputs"][0].update(baseline_disposition="TRADEOFF_ACCEPTED")))
        self.assertEqual(self.cli(lambda m:m["publication_depth"]["outputs"][0].update(baseline_disposition="TRADEOFF_ACCEPTED",approval_ref="fictional exact owner decision"))[0],0)
        self.hold(self.cli(lambda m:m["publication_depth"].update(reviewer="WRITER")))
        self.hold(self.cli(lambda m:m["publication_depth"]["outputs"][0].update(baseline_observation="")))
    def test_declaration_enforced_without_option(self):
        self.hold(self.cli(lambda m:m["publication_depth"]["outputs"][0]["sections"][0].update(non_repetitive=False),flag=False))
        self.assertEqual(self.cli(flag=False)[0],0)
        self.hold(self.cli(wrong_pin=True))
        self.hold(self.cli(lambda m:m.pop("publication_depth"),flag=False))
        self.hold(self.cli(lambda m:m["plan"]["publication_depth"]["baseline"].update(sha256="bad")))

if __name__=="__main__":unittest.main()
