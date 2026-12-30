"""Retain the exact fresh synthetic holdout and its label coverage; not a human quality score."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"examples/analytical-benchmark/holdout-20261230"
EXPECTED={
    "cases.json":"c0ead0ec3fdf27456576de29dfc599b8299dacb5e57d64c8a2807b401297d141",
    "answer-key.json":"eedb75f7e9acfe351f7fdcc20234fa2f909266d5a6273592c98658ae2df0a1a9",
    "X.txt":"5b06a041a7f4869c696a4950b15d432f4919296ba0e080f78193c5d4599fe3a3",
    "Y.txt":"8b26d264acee49b6b973062f71a7ef2335cf78a7a68d2ff5089f6b5ff348ab4d",
    "Z.txt":"5f6325b82f59d6e9de651fec5a8866a6130fb085e4590d20a9d542b8019dbfc7",
}

def classify(text, key):
    rows={}
    for line in text.splitlines():
        if not line.strip(): continue
        parts=[x.strip() for x in line.split("|")]
        if len(parts)!=4 or not all(parts) or parts[0] in rows or parts[0] not in key or parts[1] not in {"DEFECT","CONTROL"}:
            raise ValueError("malformed, extra or duplicate response")
        rows[parts[0]]=parts[1].lower()
    if rows.keys()!=key.keys():
        raise ValueError("missing response")
    return sum(rows[id]==label for id,label in key.items())

class HoldoutReceipt(unittest.TestCase):
    def test_frozen_packet_and_observed_label_counts(self):
        for file,digest in EXPECTED.items():
            self.assertEqual(hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),digest)
        key={x["id"]:x["class"] for x in json.loads((ROOT/"answer-key.json").read_text())}
        self.assertEqual(len(key),12)
        self.assertEqual(list(key.values()).count("defect"),7)
        self.assertEqual({x["id"] for x in json.loads((ROOT/"cases.json").read_text())},set(key))
        for arm in ("X","Y","Z"):
            self.assertEqual(classify((ROOT/f"{arm}.txt").read_text(),key),12)
        self.assertIn("No lift is observed.",(ROOT/"README.md").read_text())

    def test_missing_duplicate_unknown_and_misclassification_boundary(self):
        key={x["id"]:x["class"] for x in json.loads((ROOT/"answer-key.json").read_text())}
        lines=(ROOT/"X.txt").read_text().splitlines()
        for i,line in enumerate(lines):
            for mutation in (lines[:i]+lines[i+1:],lines+[line],lines[:i]+[line.replace(f"H{i+1:02d}","H99",1)]+lines[i+1:]):
                with self.assertRaises(ValueError):
                    classify("\n".join(mutation),key)
            mutated=line.replace(" | DEFECT |"," | CONTROL |",1) if " | DEFECT |" in line else line.replace(" | CONTROL |"," | DEFECT |",1)
            self.assertEqual(classify("\n".join(lines[:i]+[mutated]+lines[i+1:]),key),11)
