"""Fictional executive-overview profile tests. Not actual page or visual proof."""
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
from tests.test_publication_depth import FIXTURE, add, check

PROFILE = "OPERATING_DESK_RESEARCH_PDF"
FLAG = "--operating-desk-research-pdf"
def pdf(m, actual=False):
    return next(x for x in (m if actual else m["plan"])["publication_depth"]["outputs"] if x["id"]=="PRINT")

def profile(m):
    add(m)
    m["plan"]["publication_depth"]["profile"]=PROFILE
    # The fixture has one existing canonical figure; explicitly explain why fewer than two.
    p=pdf(m);r=pdf(m,True)
    p["pages"].insert(2,"PAGE2B")
    body=p["sections"][0]; body["pages"]=["PAGE2B"]
    r["sections"][0]["pages"]=["PAGE2B"]
    r["pages"].insert(2,dict(id="PAGE2B",capture_ref="fictional page",word_count=25,pacing_ok=True,break_observation="chapter start"))
    # Add actual overview block while maintaining existing source/canonical data.
    next(x for x in m["plan"]["outputs"] if x["id"]=="PRINT")["editorial_block_ids"].append("EXEC")
    next(x for x in m["outputs"] if x["id"]=="PRINT")["editorial_blocks"].append(dict(id="EXEC",kind="BODY",text="Review the illustrative comparison before proceeding."))
    # The overall editorial contract requires FULL block parity across formats; put distinct body block in web too.
    next(x for x in m["plan"]["outputs"] if x["id"]=="WEB")["editorial_block_ids"].append("EXEC")
    next(x for x in m["outputs"] if x["id"]=="WEB")["editorial_blocks"].append(dict(id="EXEC",kind="BODY",text="Review the illustrative comparison before proceeding."))
    webp=next(x for x in m["plan"]["publication_depth"]["outputs"] if x["id"]=="WEB")
    webr=next(x for x in m["publication_depth"]["outputs"] if x["id"]=="WEB")
    webp["sections"][0]["block_ids"].append("EXEC");webr["sections"][0]["block_ids"].append("EXEC")
    overview=dict(decision="Choose a bounded comparison",figure_ids=["F1"],visual_exception="Only one licensed illustrative exhibit is supported",evidence_boundary="Illustrative only; not an observed result",next_action="Verify independent source before action",business_case=dict(kind="ILLUSTRATIVE",audience="OPERATOR",subject="Illustrative repair company",role="Branch manager",pain="Unmatched completion and invoice records",decision_action="Compare the same eligible jobs",claim_ids=["C1"],source_ids=["S1"]))
    p["sections"].append(dict(id="OVERVIEW",role="EXECUTIVE_OVERVIEW",objective="Orient the executive decision",takeaway="Compare safely",value_kind="DECISION",pages=["PAGE2"],block_ids=["EXEC"],exception_reason=None,overview=overview))
    r["sections"].append(dict(id="OVERVIEW",pages=["PAGE2"],block_ids=["EXEC"],observation="Fictional page review",evidence_ref="fictional capture",takeaway_supported=True,contribution_substantive=True,non_repetitive=True,sparse_exception_resolved=None,
        overview=dict(figure_ids=["F1"],decision_visible=True,boundary_visible=True,next_action_visible=True,readable_accessible=True,brand_visual_review=True,business_case=dict(kind="ILLUSTRATIVE",claim_ids=["C1"],source_ids=["S1"],case_label_visible=True,role_pain_action_visible=True,source_and_evidence_boundary_checked=True))))

class ExecutiveOverview(unittest.TestCase):
    def cli(self,mutate=lambda m:None,*,enabled=True,flag=True):
        m=copy.deepcopy(FIXTURE)
        if enabled: profile(m)
        else: add(m)
        mutate(m)
        raw=json.dumps(m).encode();pin=check.canonical_hash(m["plan"]);out=io.StringIO()
        with patch.object(Path,"open",lambda path,*a,**kw:io.BytesIO(raw)),redirect_stdout(out):
            code=check.main(["fiction.json","--expected-plan-sha256",pin,"--publication-depth"]+([FLAG] if flag else []))
        return code,json.loads(out.getvalue())
    def hold(self,result):
        self.assertEqual(result[0],2,result);self.assertEqual(result[1]["status"],"HOLD")
    def test_profile_and_legacy(self):
        self.assertEqual(self.cli()[0],0,self.cli())
        self.assertEqual(self.cli(flag=False)[0],0,self.cli(flag=False))
        self.assertEqual(self.cli(enabled=False,flag=False)[0],0)
        self.hold(self.cli(enabled=False))
    def test_missing_duplicate_wrong_position(self):
        def missing(m):
            p=pdf(m);r=pdf(m,True)
            p["sections"][-1].update(role="SUBSTANTIVE");p["sections"][-1].pop("overview");r["sections"][-1].pop("overview")
        self.hold(self.cli(missing,flag=False))
        def duplicate(m):
            p=pdf(m); r=pdf(m,True)
            o=copy.deepcopy(p["sections"][-1]);o["id"]="OVERVIEW2";o["takeaway"]="Different";p["sections"].append(o)
            a=copy.deepcopy(r["sections"][-1]);a["id"]="OVERVIEW2";r["sections"].append(a)
        self.hold(self.cli(duplicate))
        def wrong_position(m):
            p=pdf(m);r=pdf(m,True)
            p["sections"][-1]["pages"]=["PAGE2B"];r["sections"][-1]["pages"]=["PAGE2B"]
            p["sections"][0]["pages"]=["PAGE2"];r["sections"][0]["pages"]=["PAGE2"]
        self.hold(self.cli(wrong_position))
        def not_first_cover(m):
            p=pdf(m);r=pdf(m,True)
            p["sections"][1]["pages"]=["PAGE3"];r["sections"][1]["pages"]=["PAGE3"]
            p["sections"][2]["pages"]=["PAGE1"];r["sections"][2]["pages"]=["PAGE1"]
        self.hold(self.cli(not_first_cover))
    def test_cover_has_its_own_physical_page(self):
        variants=(("BODY","SUBSTANTIVE"),("OVERVIEW","EXECUTIVE_OVERVIEW"),
                  *((("APPENDIX",role) for role in ("APPENDIX","CHECKLIST","EXHIBIT","REFERENCE"))))
        for sid,role in variants:
            for first in (False, True):
                for flag in (False, True):
                    def overlap(m):
                        for side in (False, True):
                            section=next(s for s in pdf(m,side)["sections"] if s["id"]==sid)
                            if not side: section["role"]=role
                            pages=section["pages"]
                            section["pages"]=["PAGE1"]+pages if first else pages+["PAGE1"]
                    with self.subTest(section=sid,role=role,first=first,flag=flag):
                        result=self.cli(overlap,flag=flag)
                        self.hold(result)
                        self.assertIn("cover requires its own physical page",result[1]["error"])
    def test_evidence_and_review(self):
        for key,value in [("decision",""),("evidence_boundary",""),("next_action",""),("figure_ids",[]),("figure_ids",["BAD"]),("figure_ids",["F1","F1"]),("visual_exception",None)]:
            with self.subTest(key=key,value=value):self.hold(self.cli(lambda m:pdf(m)["sections"][-1]["overview"].update({key:value})))
        for key,value in [("figure_ids",[]),("decision_visible",False),("boundary_visible",False),("next_action_visible",False),("readable_accessible",False),("brand_visual_review",False)]:
            with self.subTest(key=key):self.hold(self.cli(lambda m:pdf(m,True)["sections"][-1]["overview"].update({key:value})))
        def other_brand(m):
            m["plan"]["publication_depth"].pop("profile")
        self.hold(self.cli(other_brand,flag=False))
    def test_profile_cannot_be_removed_without_gate(self):
        def remove(m):
            m["plan"]["publication_depth"].pop("profile")
        self.hold(self.cli(remove))
        self.hold(self.cli(lambda m:m["plan"]["publication_depth"].update(profile="UNKNOWN")))

    def test_visual_count_and_two_three_supported(self):
        def count(m,n):
            for i in range(2,n+1):
                fid=f"F{i}"
                canonical=copy.deepcopy(m["figures"][0]);canonical.update(id=fid,number=str(i),label=f"Fictional comparison {i}",source_asset_sha256=str(i)*64)
                m["figures"].append(canonical)
                for planned,actual in zip(m["plan"]["outputs"],m["outputs"]):
                    if planned["mode"]!="FULL":continue
                    planned["figure_ids"].append(fid)
                    f=copy.deepcopy(actual["figures"][0]);f.update(id=fid,number=str(i),label=canonical["label"],source_asset_sha256=canonical["source_asset_sha256"]);actual["figures"].append(f)
            m["plan"]["canonical_sha256"]=check.canonical_hash({k:m[k] for k in ("sources","metrics","claims","figures","glossary")})
            refs=[f"F{i}" for i in range(1,n+1)]
            pdf(m)["sections"][-1]["overview"].update(figure_ids=refs,visual_exception=None)
            pdf(m,True)["sections"][-1]["overview"]["figure_ids"]=refs
        for n in (2,3):
            with self.subTest(n=n):self.assertEqual(self.cli(lambda m:count(m,n))[0],0)
        self.hold(self.cli(lambda m:count(m,4)))
        def second_pdf(m):
            for holder in (m["plan"],m):
                new=copy.deepcopy(next(o for o in holder["outputs"] if o["id"]=="PRINT"));new["id"]="PRINT2";holder["outputs"].append(new)
                new_depth=copy.deepcopy(pdf(m,holder is m));new_depth["id"]="PRINT2";holder["publication_depth"]["outputs"].append(new_depth)
        self.assertEqual(self.cli(second_pdf)[0],0)
        def missing_second(m):
            second_pdf(m)
            p=next(o for o in m["plan"]["publication_depth"]["outputs"] if o["id"]=="PRINT2")
            r=next(o for o in m["publication_depth"]["outputs"] if o["id"]=="PRINT2")
            p["sections"][-1].update(role="SUBSTANTIVE");p["sections"][-1].pop("overview");r["sections"][-1].pop("overview")
        self.hold(self.cli(missing_second))

    def test_real_cli_profile_and_external_pin(self):
        m=copy.deepcopy(FIXTURE);profile(m);pin=check.canonical_hash(m["plan"])
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"case.json"
            cmd=[sys.executable,str(Path(check.__file__)),str(f),"--expected-plan-sha256",pin,"--publication-depth",FLAG]
            f.write_text(json.dumps(m));run=subprocess.run(cmd,capture_output=True,text=True,check=False)
            self.assertEqual(run.returncode,0,run.stdout+run.stderr)
            m["plan"]["publication_depth"].pop("profile");f.write_text(json.dumps(m));run=subprocess.run(cmd,capture_output=True,text=True,check=False)
            self.assertEqual(run.returncode,2,run.stdout+run.stderr);self.assertEqual(json.loads(run.stdout)["status"],"HOLD")
            cmd[cmd.index(pin)]=check.canonical_hash(m["plan"]);run=subprocess.run(cmd,capture_output=True,text=True,check=False)
            self.assertEqual(run.returncode,2,run.stdout+run.stderr);self.assertIn("frozen profile required",json.loads(run.stdout)["error"])

    def test_absent_case_previously_passed(self):
        def missing_both(m):
            for side in (False,True):pdf(m,side)["sections"][-1]["overview"].pop("business_case")
        # Exact prior profile receipt previously passed with no case at all.
        self.hold(self.cli(missing_both,flag=False))

    def test_business_case_required_and_illustrative(self):
        self.assertEqual(self.cli()[0],0)
        for side in (False,True):
            self.hold(self.cli(lambda m:pdf(m,side)["sections"][-1]["overview"].pop("business_case")))
        for key,value in (("kind","UNKNOWN"),("audience","GENERAL"),("subject",""),("role",""),("pain",""),("decision_action",""),("claim_ids",[]),("claim_ids",["C4"]),("claim_ids",["C1","C1"]),("claim_ids",["MISSING"]),("source_ids",[]),("source_ids",["MISSING"]),("source_ids",["S1","S1"])):
            with self.subTest(key=key,value=value):
                self.hold(self.cli(lambda m:pdf(m)["sections"][-1]["overview"]["business_case"].update({key:value})))
        for key,value in (("kind","ACTUAL"),("claim_ids",["C2"]),("source_ids",[]),("case_label_visible",False),("role_pain_action_visible",False),("source_and_evidence_boundary_checked",False)):
            with self.subTest(key=key): self.hold(self.cli(lambda m:pdf(m,True)["sections"][-1]["overview"]["business_case"].update({key:value})))

    def test_actual_case_requires_exact_observed_or_reported_claim(self):
        def reclassify(m,kind="REPORTED"):
            claim=next(c for c in m["claims"] if c["id"]=="C1")
            claim.update(category=kind,text="Fictional reported operational case",qualification="Fictional fixture; no real-world assertion")
            metric=next(x for x in m["metrics"] if x["id"]=="M_COST")
            metric["status"]=kind
            for o in m["outputs"]:
                for c in o["claims"]:
                    if c["id"]=="C1":
                        # Existing output parity binds exact canonical claim fields.
                        for field in ("category","text","qualification"):
                            if field in c:c[field]=claim[field]
            m["plan"]["canonical_sha256"]=check.canonical_hash({k:m[k] for k in ("sources","metrics","claims","figures","glossary")})
        def actual(m,kind="REPORTED"):
            reclassify(m,kind)
            pdf(m)["sections"][-1]["overview"]["business_case"].update(kind="ACTUAL",subject="Fictional named source fixture")
            pdf(m,True)["sections"][-1]["overview"]["business_case"]["kind"]="ACTUAL"
        for kind in ("OBSERVED","REPORTED"):
            with self.subTest(kind=kind): self.assertEqual(self.cli(lambda m:actual(m,kind))[0],0,self.cli(lambda m:actual(m,kind)))
        for kind in ("SYNTHETIC","FORECAST","INFERRED"):
            with self.subTest(kind=kind): self.hold(self.cli(lambda m:actual(m,kind)))
        self.hold(self.cli(reclassify))
        def unrelated_source(m):
            actual(m)
            source=copy.deepcopy(m["sources"][0]);source["id"]="S2";source["url"]="https://example.org/unrelated";m["sources"].append(source)
            m["plan"]["canonical_sha256"]=check.canonical_hash({k:m[k] for k in ("sources","metrics","claims","figures","glossary")})
            pdf(m)["sections"][-1]["overview"]["business_case"]["source_ids"]=["S2"]
            pdf(m,True)["sections"][-1]["overview"]["business_case"]["source_ids"]=["S2"]
        self.hold(self.cli(unrelated_source))
