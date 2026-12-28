"""Frozen synthetic conformance cases; CLI exercised, not provider/source/renderer proof."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/editorial-evidence-positive.json"
CLI = ROOT / "scripts/check_editorial_evidence.py"
PIN = "fabd0b3cb8ef2d9e260bdce68aff26efba09d3f02d6ff8092a1d93850c43999d"

def hash_json(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()).hexdigest()

def repin(m):
    # Only for intentional synthetic policy tests. Live plans are pinned independently before execution.
    m["plan"]["canonical_sha256"] = hash_json({k: m[k] for k in ("sources","metrics","claims","figures","glossary")})
    return hash_json(m["plan"])

def set_path(m, path, value):
    node = m
    for key in path[:-1]: node = node[key]
    node[path[-1]] = value

def cases(fixture):
    def mod(case, path, value, expected, repin_test=False):
        m = copy.deepcopy(fixture); set_path(m, path, value)
        return (case, m, repin(m) if repin_test else PIN, expected, None)
    yield ("P01-positive-article-pdf-channel", copy.deepcopy(fixture), PIN, 0, None)
    yield mod("P02-glossary-substring-no-trigger", ["outputs",0,"editorial_blocks",2,"text"], "OnBranding is a synthetic token, not the exact term.", 0)
    yield mod("P03-heading-acronym-no-trigger", ["outputs",1,"editorial_blocks",0,"text"], "USD", 0)
    yield mod("N01-plan-shrink", ["plan","outputs"], fixture["plan"]["outputs"][:1], 2)
    yield mod("N02-canonical-evidence-drift", ["metrics",0,"value"], "8", 2)
    yield mod("N03-missing-source-locator", ["sources",0,"locator"], "", 2, True)
    yield mod("N04-sample-count-mismatch", ["metrics",0,"sample_coverage","missing"], 3, 2, True)
    yield mod("N05-ratio-mismatch", ["metrics",0,"derivation","numerator"], "26", 2, True)
    yield mod("N06-zero-denominator", ["metrics",0,"derivation","denominator"], "0", 2, True)
    yield mod("N07-pp-unit-mismatch", ["metrics",1,"unit"], "percent", 2, True)
    yield mod("N08-fx-rate-mismatch", ["metrics",2,"derivation","denominator"], "1.2", 2, True)
    yield mod("N09-fx-future-date", ["metrics",2,"derivation","fx_date"], "2027-01-01", 2, True)
    yield mod("N10-unknown-is-not-zero", ["metrics",3,"value"], "0", 2, True)
    yield mod("N11-duplicate-source-ID", ["sources"], fixture["sources"]*2, 2, True)
    yield mod("N12-output-missing", ["outputs"], fixture["outputs"][:2], 2)
    yield mod("N13-claim-category-drift", ["outputs",1,"claims",0,"category"], "OBSERVED", 2)
    yield mod("N14-claim-qualification-drift", ["outputs",2,"claims",0,"qualification"], "Measured performance", 2)
    yield mod("N15-currency-drift", ["outputs",1,"claims",0,"values",0,"currency"], "EUR", 2)
    yield mod("N16-value-drift", ["outputs",2,"claims",0,"values",0,"value"], "2.6", 2)
    yield mod("N17-CTA-drift", ["outputs",2,"cta"], "https://example.org/wrong", 2)
    yield mod("N18-rights-drift", ["outputs",1,"figures",0,"rights_id"], "UNKNOWN-RIGHTS", 2)
    yield mod("N19-figure-number-drift", ["outputs",0,"figures",0,"number"], "2", 2)
    yield mod("N20-revision-drift", ["outputs",1,"revision"], "b"*40, 2)
    yield mod("N21-missing-chart-equivalent", ["outputs",0,"semantic","chart_equivalent"], {"status":"NA","evidence_sha256":None,"reason":"Not run"}, 2)
    yield mod("N22-unobserved-PDF-tags", ["outputs",1,"semantic","tags"], {"status":"UNKNOWN","evidence_sha256":None,"reason":"Not inspected"}, 2)
    yield mod("N23-heading-case", ["outputs",0,"editorial_blocks",0,"text"], "ALL CAPS HEADLINE", 2)
    yield mod("N24-exact-glossary", ["outputs",1,"editorial_blocks",2,"text"], "OnBrand is unintended.", 2)
    yield mod("N25-duplicate-caption", ["outputs",0,"editorial_blocks",2], {"id":"B1","kind":"CAPTION","text":"Illustrative evidence only"}, 2)
    yield mod("N26-missing-editorial-block", ["outputs",0,"editorial_blocks"], fixture["outputs"][0]["editorial_blocks"][:2], 2)
    yield mod("N31-clipped-mobile", ["outputs",0,"semantic","narrow_viewport"], {"status":"HOLD","evidence_sha256":None,"reason":"390px clips axis labels"}, 2)
    yield mod("N32-overlong-footer", ["outputs",1,"editorial_blocks",3,"text"], "Long unnecessary boilerplate " * 8, 2)
    yield mod("N33-metric-label-drift", ["outputs",2,"claims",0,"values",0,"label"], "Cost per generated image", 2)
    yield mod("N34-figure-evidence-label-drift", ["outputs",1,"figures",0,"label"], "Actual performance", 2)
    yield mod("P05-concise-footer-no-trigger", ["outputs",1,"editorial_blocks",3,"text"], "Research edition | 01", 0)
    yield mod("N35-date-parity", ["outputs",1,"as_of"], "2026-12-26", 2)
    yield mod("N36-FX-original-currency-parity", ["outputs",1,"claims",2,"values",0,"fx_original_currency"], "GBP", 2)
    m = copy.deepcopy(fixture)
    m["plan"]["outputs"][2]["cta"] = m["outputs"][2]["cta"] = "https://example.org/research#decision"
    yield ("P06-exact-CTA-anchor",m,repin(m),0,None)
    m = copy.deepcopy(fixture)
    m["metrics"][3].update(status="SYNTHETIC",value="0",unknown_reason=None,input_sha256="3"*64,derivation=copy.deepcopy(m["metrics"][0]["derivation"]))
    m["metrics"][3]["derivation"].update(kind="DIRECT",numerator=None,denominator=None,numerator_unit=None,denominator_unit=None)
    m["metrics"][3]["sample_coverage"] = {"eligible":0,"observed":0,"missing":0,"unknown_reason":None}
    m["claims"][3].update(category="SYNTHETIC",qualification="Known synthetic zero.")
    for out in m["outputs"][:2]:
        out["claims"][3].update(category="SYNTHETIC",qualification="Known synthetic zero.")
        out["claims"][3]["values"][0]["value"]="0"
    yield ("P07-known-zero-is-not-unknown",m,repin(m),0,None)
    m = copy.deepcopy(fixture)
    m["plan"]["outputs"][1]["claim_ids"].remove("C4")
    m["outputs"][1]["claims"] = m["outputs"][1]["claims"][:3]
    yield ("N37-full-PDF-missing-claim",m,repin(m),2,None)
    m = copy.deepcopy(fixture)
    m["plan"]["outputs"][0]["claim_ids"].remove("C4")
    m["outputs"][0]["claims"] = m["outputs"][0]["claims"][:3]
    m["plan"]["outputs"][1]["mode"] = m["outputs"][1]["mode"] = "EXCERPT"
    yield ("N38-derivative-claim-outside-canonical",m,repin(m),2,None)
    m = copy.deepcopy(fixture)
    m["plan"]["canonical_output_id"] = "PRINT"; m["plan"]["outputs"] = [m["plan"]["outputs"][1]]; m["outputs"] = [m["outputs"][1]]
    yield ("P08-standalone-PDF",m,repin(m),0,None)
    m = copy.deepcopy(m)
    m["plan"]["outputs"][0]["format"] = m["outputs"][0]["format"] = "DECK"
    m["outputs"][0]["semantic"]["slide_render"] = m["outputs"][0]["semantic"].pop("tags")
    yield ("P09-standalone-deck",m,repin(m),0,None)
    m = copy.deepcopy(fixture)
    m["outputs"][0]["editorial_blocks"][0]["text"] = "ALL CAPS HEADLINE"
    m["outputs"][0]["reviewed_warning_reasons"]["H1:HEADING_CASE"] = "Intentional quoted label reviewed by editor."
    yield ("P04-reviewed-exception",m,PIN,0,None)
    m = copy.deepcopy(fixture)
    m["claims"][1]["contradictions"] = ["S1"]
    yield ("N27-selective-unresolved-contradiction",m,repin(m),2, [["PRINT","UNRESOLVED_CONTRADICTION"],["WEB","UNRESOLVED_CONTRADICTION"]])
    m = copy.deepcopy(fixture)
    correction = copy.deepcopy(m["claims"][1])
    correction.update(id="C5", supersedes="C2", correction_reason="Corrected source interpretation")
    m["claims"].append(correction)
    yield ("N28-selective-stale-correction",m,repin(m),2,[["PRINT","STALE_CLAIM"],["WEB","STALE_CLAIM"]])
    m = copy.deepcopy(fixture)
    m["claims"][0].update(supersedes="C2",correction_reason="Synthetic cycle")
    m["claims"][1].update(supersedes="C1",correction_reason="Synthetic cycle")
    yield ("N29-correction-cycle",m,repin(m),2,None)
    m = copy.deepcopy(fixture)
    m["outputs"][1]["status"]="NOT_RUN"; m["outputs"][1]["reason"]="PDF render unavailable"
    yield ("N30-not-run-PDF",m,PIN,2,[["PRINT","OUTPUT_NOT_RUN"]])

class EditorialEvidenceTest(unittest.TestCase):
    def test_frozen_cli_cases(self):
        fixture = json.loads(FIXTURE.read_text())
        expected_ids = ["P01-positive-article-pdf-channel","P02-glossary-substring-no-trigger","P03-heading-acronym-no-trigger","N01-plan-shrink","N02-canonical-evidence-drift","N03-missing-source-locator","N04-sample-count-mismatch","N05-ratio-mismatch","N06-zero-denominator","N07-pp-unit-mismatch","N08-fx-rate-mismatch","N09-fx-future-date","N10-unknown-is-not-zero","N11-duplicate-source-ID","N12-output-missing","N13-claim-category-drift","N14-claim-qualification-drift","N15-currency-drift","N16-value-drift","N17-CTA-drift","N18-rights-drift","N19-figure-number-drift","N20-revision-drift","N21-missing-chart-equivalent","N22-unobserved-PDF-tags","N23-heading-case","N24-exact-glossary","N25-duplicate-caption","N26-missing-editorial-block","N31-clipped-mobile","N32-overlong-footer","N33-metric-label-drift","N34-figure-evidence-label-drift","P05-concise-footer-no-trigger","N35-date-parity","N36-FX-original-currency-parity","P06-exact-CTA-anchor","P07-known-zero-is-not-unknown","N37-full-PDF-missing-claim","N38-derivative-claim-outside-canonical","P08-standalone-PDF","P09-standalone-deck","P04-reviewed-exception","N27-selective-unresolved-contradiction","N28-selective-stale-correction","N29-correction-cycle","N30-not-run-PDF"]
        planned = list(cases(fixture))
        self.assertEqual([row[0] for row in planned], expected_ids)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            for cid,m,pin,exit_code,holds in planned:
                with self.subTest(case=cid):
                    path.write_text(json.dumps(m),encoding="utf-8")
                    run = subprocess.run([sys.executable,str(CLI),str(path),"--expected-plan-sha256",pin],capture_output=True,text=True,check=False)
                    self.assertEqual(run.returncode,exit_code,run.stdout+run.stderr)
                    result=json.loads(run.stdout)
                    self.assertEqual(result["status"],"STRUCTURE_CONSISTENT" if exit_code == 0 else "HOLD")
                    if holds is not None: self.assertEqual(result["holds"],holds)
            path.write_text('{"schema":"editorial-evidence/v1","schema":"editorial-evidence/v1"}')
            run=subprocess.run([sys.executable,str(CLI),str(path),"--expected-plan-sha256",PIN],capture_output=True,text=True,check=False)
            self.assertEqual(run.returncode,2)
            self.assertIn("duplicate JSON key",run.stdout)

if __name__ == "__main__":
    unittest.main()
