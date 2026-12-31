#!/usr/bin/env python3
"""Bounded, offline editorial manifest consistency checker. Exit 0 = structural
consistency only; exit 2 = HOLD. Does not inspect artifact bytes, fetch sources,
certify accessibility/indexing, authenticate reviewers or authorize release."""
from __future__ import annotations
import argparse
from datetime import date
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit

MAX_BYTES = 1_000_000
SCHEMA = "editorial-evidence/v1"
STATES = {"OBSERVED", "REPORTED", "INFERRED", "FORECAST", "SYNTHETIC", "CONCEPTUAL", "UNKNOWN"}
UNITS = {"count", "ratio", "percent", "percentage_point", "currency", "currency_per_unit", "minute", "second"}
FORMATS = {"ARTICLE", "PDF", "DECK", "CHANNEL"}
SEMANTIC = {
    "ARTICLE": {"headings", "tables", "chart_equivalent", "reading_order", "link_targets", "locale_layout", "narrow_viewport", "indexing"},
    "PDF": {"headings", "tables", "chart_equivalent", "reading_order", "link_targets", "tags", "locale_layout"},
    "DECK": {"headings", "tables", "chart_equivalent", "reading_order", "link_targets", "locale_layout", "slide_render"},
    "CHANNEL": {"chart_equivalent", "reading_order", "link_targets", "locale_layout"},
}
OPTIONAL_NA = {"tables", "chart_equivalent"}
ID = re.compile(r"[A-Z][A-Z0-9_-]{0,63}\Z")
HEX = re.compile(r"[a-f0-9]{64}\Z")
DEC = re.compile(r"-?(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,8})?\Z")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def fields(row, keys, where):
    require(type(row) is dict and set(row) == set(keys.split()), where + ": missing or extra field")

def string(x, where, limit=2048):
    require(type(x) is str and 0 < len(x) <= limit and x.strip() == x and
            all(c.isprintable() for c in x), where + ": expected nonblank bounded text")
    return x

def choice(x, valid, where):
    require(type(x) is str and x in valid, where + ": invalid status")
    return x

def digest(x, where):
    require(type(x) is str and HEX.fullmatch(x) is not None, where + ": invalid SHA-256")
    return x

def iso_date(x, where):
    require(type(x) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) is not None, where + ": invalid ISO date")
    return date.fromisoformat(x)

def number(x, where):
    require(type(x) is str and DEC.fullmatch(x) is not None, where + ": expected canonical decimal string")
    return Decimal(x)

def ident(x, where):
    require(type(x) is str and ID.fullmatch(x) is not None, where + ": invalid stable ID")
    return x

def indexed(rows, where):
    require(type(rows) is list and len(rows) <= 5000, where + ": invalid row list")
    out = {}
    for row in rows:
        require(type(row) is dict and "id" in row, where + ": missing ID")
        key = ident(row["id"], where)
        require(key not in out, where + ": duplicate ID " + key)
        out[key] = row
    return out

def ids(rows, known, where, nonempty=False):
    require(type(rows) is list and len(rows) <= 5000 and (not nonempty or rows), where + ": invalid ID list")
    checked = [ident(i, where) for i in rows]
    require(len(set(checked)) == len(checked) and set(checked) <= set(known), where + ": duplicate or unresolved ID")
    return set(checked)

def source_url(x, allow_fragment=False):
    string(x, "source URL")
    p = urlsplit(x)
    require(p.scheme == "https" and bool(p.hostname) and not p.username and not p.password and (allow_fragment or not p.fragment), "source URL: use canonical public HTTPS URL or DOI URL without credentials/fragment; never secret query parameters")

def unit(row):
    choice(row["unit"], UNITS, "unit")
    c = row["currency"]
    require((type(c) is str and re.fullmatch(r"[A-Z]{3}", c) is not None)
            if row["unit"] in {"currency", "currency_per_unit"} else c is None,
            "currency code required only for currency metrics")

def canonical_hash(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode()).hexdigest()

def unique_keys(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "duplicate JSON key")
        out[k] = v
    return out

def reject_constant(_):
    raise ValueError("nonfinite JSON constant")

def read(raw):
    require(len(raw) <= MAX_BYTES, "manifest too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys, parse_constant=reject_constant)

def editorial_warnings(blocks, glossary):
    """Conservative, exact-match observations; not general language quality."""
    fields(glossary, "forbidden_terms uppercase_exceptions max_footer_chars", "glossary")
    max_footer = glossary["max_footer_chars"]
    require(type(max_footer) is int and 30 <= max_footer <= 500, "invalid footer length budget")
    for name in ("forbidden_terms", "uppercase_exceptions"):
        require(type(glossary[name]) is list and len(glossary[name]) <= 500, "invalid glossary")
        for term in glossary[name]:
            string(term, "glossary term", 100)
    require(len(set(glossary["forbidden_terms"])) == len(glossary["forbidden_terms"]), "duplicate glossary term")
    seen, warnings = set(), []
    for key, block in indexed(blocks, "editorial blocks").items():
        fields(block, "id kind text", key)
        choice(block["kind"], {"HEADING", "CAPTION", "BODY", "FOOTER"}, "block kind")
        t = string(block["text"], key, 8000)
        if block["kind"] == "HEADING":
            letters = [c for c in t if c.isalpha()]
            if letters and (letters[0].islower() or (len(letters) > 3 and t.isupper()
                          and t not in glossary["uppercase_exceptions"])):
                warnings.append((key, "HEADING_CASE"))
        if block["kind"] == "CAPTION":
            norm = " ".join(unicodedata.normalize("NFC", t).casefold().split())
            if norm in seen:
                warnings.append((key, "DUPLICATE_CAPTION"))
            seen.add(norm)
        if block["kind"] == "FOOTER" and len(t) > max_footer:
            warnings.append((key, "FOOTER_LENGTH"))
        for term in glossary["forbidden_terms"]:
            if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", t):
                warnings.append((key, "GLOSSARY:" + term))
    return warnings


DEPTH_ROLES = {"SUBSTANTIVE", "COVER", "CHECKLIST", "EXHIBIT", "APPENDIX", "REFERENCE"}
DEPTH_VALUE = {"WORKED_EXAMPLE", "DECISION", "EVIDENCE", "ACTION"}
DESK_RESEARCH_PROFILE = "OPERATING_DESK_RESEARCH_PDF"
def validate_cover_renders(receipts, cover_pages, where):
    covers=indexed(receipts,where+" final cover render observations")
    require(set(covers)==set(cover_pages),where+": exact physical cover render coverage required")
    for page,cover in covers.items():
        fields(cover,"id compositing_mismatch viewer_disagreed background_treatment background_only opaque_rgb_verified text_selectable renderers intended_viewer",page+" cover render")
        require(type(cover["compositing_mismatch"]) is bool and type(cover["viewer_disagreed"]) is bool and
                (not cover["viewer_disagreed"] or cover["compositing_mismatch"]),page+": compositing discrepancy must be recorded")
        treatment=choice(cover["background_treatment"],{"NATIVE","OPAQUE_DEVICE_RGB"},page+" background treatment")
        require(not cover["compositing_mismatch"] or treatment=="OPAQUE_DEVICE_RGB",page+": unresolved cover compositing discrepancy")
        if treatment=="OPAQUE_DEVICE_RGB":
            require(cover["background_only"] is True and cover["opaque_rgb_verified"] is True,page+": verify opaque DeviceRGB background only")
        else:
            require(cover["background_only"] is None and cover["opaque_rgb_verified"] is None,page+": unexpected flattening observations")
        require(cover["text_selectable"] is True,page+": native cover text must remain selectable")
        renderers=indexed(cover["renderers"],page+" independent PDF renderers")
        require(2<=len(renderers)<=20,page+": at least two independent PDF rendering engines required")
        engines=[]
        for rid,renderer in renderers.items():
            fields(renderer,"id engine version capture_ref palette_matches",rid+" actual final cover capture")
            engines.append(string(renderer["engine"],rid+" rendering engine").casefold())
            for name in ("version","capture_ref"):string(renderer[name],rid+" "+name)
            require(renderer["palette_matches"] is True,rid+": actual cover differs from approved palette")
        require(len(set(engines))==len(engines),page+": duplicate PDF rendering engine is not independent")
        viewer=cover["intended_viewer"]
        fields(viewer,"status environment evidence_ref palette_matches",page+" intended-viewer result")
        status=choice(viewer["status"],{"CONFIRMED","UNAVAILABLE"},page+" intended viewer")
        for name in ("environment","evidence_ref"):string(viewer[name],page+" viewer "+name)
        require(viewer["palette_matches"] is (True if status=="CONFIRMED" else None),page+": intended-viewer observation inconsistent")
        require(not cover["viewer_disagreed"] or status=="CONFIRMED",page+": previously reported viewer discrepancy requires actual readback")


def validate_pdf_layout(plan, actual, page_ids, expected, output, where, cover_pages):
    """Validate declared actual PDF fragments; no renderer or truth authentication."""
    fields(plan, "cover_palette_ref tables product_visuals", where + " PDF layout plan")
    fields(actual, "inventory_checked palette_checked type_and_content_preserved tables product_visuals cover_renders", where + " PDF layout review")
    string(plan["cover_palette_ref"], where + " approved palette/source reference")
    require(all(actual[name] is True for name in ("inventory_checked", "palette_checked", "type_and_content_preserved")),
            where + ": PDF layout review incomplete")
    validate_cover_renders(actual["cover_renders"],cover_pages,where)
    planned=indexed(plan["tables"],where+" table plan")
    observed=indexed(actual["tables"],where+" table observations")
    require(set(planned)==set(observed) and bool(planned)==(output["semantic"]["tables"]["status"]=="PASS"),
            where+": exact table inventory or no-table semantic evidence required")
    for tid,table in planned.items():
        fields(table,"id row_ids fits_one_page fit_evidence_ref continuation_reason",tid+" planned table")
        string(table["fit_evidence_ref"],tid+" measured fit at approved type, margins and size")
        rows=table["row_ids"]
        ids(rows,rows,tid+" planned data rows",True)
        fitted=table["fits_one_page"]
        require(type(fitted) is bool,tid+": measured one-page fit required")
        if fitted: require(table["continuation_reason"] is None,tid+": compact table must not have continuation")
        else: string(table["continuation_reason"],tid+" deliberate continuation rationale")
        result=observed[tid]
        fields(result,"id fragments",tid+" actual table")
        fragments=result["fragments"]
        require(type(fragments) is list and 0<len(fragments)<=len(page_ids),tid+": observed fragments required")
        require(not fitted or len(fragments)==1,tid+": compact table must stay on one page")
        require(fitted or len(fragments)>1,tid+": oversized table continuation differs from approved measurement")
        seen=[]; page_numbers=[]
        for i,fragment in enumerate(fragments):
            fields(fragment,"page_id row_ids header_visible continuation_visible readable capture_ref",tid+" actual fragment")
            require(fragment["page_id"] in page_ids,tid+": unknown physical page")
            page_numbers.append(page_ids.index(fragment["page_id"]))
            ids(fragment["row_ids"],rows,tid+" actual fragment rows",True)
            if len(fragments)>1: require(len(fragment["row_ids"])>=2,tid+": orphan header or one data row")
            require(fragment["header_visible"] is True and fragment["readable"] is True and
                    fragment["continuation_visible"] is (i>0),tid+": incomplete table header/continuation or readability")
            string(fragment["capture_ref"],tid+" actual final-page capture")
            seen.extend(fragment["row_ids"])
        require(page_numbers==list(range(page_numbers[0],page_numbers[0]+len(page_numbers))),tid+": fragmented pages must be ordered and consecutive")
        require(seen==rows,tid+": actual table row order/membership differs")
    figures=indexed(plan["product_visuals"],where+" product visual plan")
    seen=indexed(actual["product_visuals"],where+" product visual results")
    require(set(figures)==set(seen) and set(figures)<=set(expected["figure_ids"]),where+": exact mapped product visual inventory required")
    for fid,visual in figures.items():
        fields(visual,"id kind scope evidence_ref",fid+" product visual plan")
        choice(visual["kind"],{"ACTUAL","CONCEPT"},fid+" product visual evidence type")
        for name in ("scope","evidence_ref"): string(visual[name],fid+" "+name)
        result=seen[fid]
        fields(result,"id kind scope_label_visible evidence_checked capture_ref",fid+" actual product visual")
        require(result["kind"]==visual["kind"] and result["scope_label_visible"] is True and result["evidence_checked"] is True,
                fid+": product visual scope/evidence review incomplete")
        string(result["capture_ref"],fid+" actual product visual capture")


def validate_publication_depth(plan, manifest, expected, outputs, required, desk_required=False):
    declared = "publication_depth" in plan or "publication_depth" in manifest
    if not (required or declared or desk_required):
        return
    require("publication_depth" in plan and "publication_depth" in manifest,
            "publication depth: frozen plan and actual observations required")
    depth, actual = plan["publication_depth"], manifest["publication_depth"]
    fields(depth, "author baseline outputs" + (" profile" if "profile" in depth else ""), "publication depth")
    profile=depth.get("profile")
    if "profile" in depth:
        choice(profile,{DESK_RESEARCH_PROFILE},"publication depth profile")
    require(not desk_required or profile==DESK_RESEARCH_PROFILE,"Operating Desk research PDF: frozen profile required")
    fields(actual, "reviewer outputs", "publication depth observations")
    author=string(depth["author"], "depth author")
    reviewer=string(actual["reviewer"], "depth independent reviewer")
    require(author.casefold()!=reviewer.casefold(), "publication depth: fresh independent reviewer required")
    baseline=depth["baseline"]
    fields(baseline, "ref sha256 comparability", "depth baseline")
    string(baseline["ref"], "comparable prior or peer publication reference")
    digest(baseline["sha256"], "comparable baseline snapshot")
    string(baseline["comparability"], "comparable reader need, scope and format")
    planned=indexed(depth["outputs"], "depth planned outputs")
    observed=indexed(actual["outputs"], "depth observed outputs")
    full={key for key,row in expected.items() if row["mode"]=="FULL" and row["format"] in {"ARTICLE","PDF","DECK"}}
    require(full and set(planned)==set(observed)==full, "publication depth: cover all planned FULL publications")
    require(profile!=DESK_RESEARCH_PROFILE or any(expected[key]["format"]=="PDF" for key in full),
            "Operating Desk research PDF: at least one FULL PDF required")
    if profile==DESK_RESEARCH_PROFILE:
        canonical_claims=indexed(manifest["claims"],"case canonical claims")
        canonical_sources=indexed(manifest["sources"],"case canonical sources")
    for key,row in planned.items():
        desk_pdf=profile==DESK_RESEARCH_PROFILE and expected[key]["format"]=="PDF"
        is_pdf=expected[key]["format"]=="PDF"
        fields(row, "id publication_size pages sections"+(" pdf_layout" if is_pdf else ""), key + " depth plan")
        string(row["publication_size"], key + " exact publication size")
        pages=row["pages"]
        require(type(pages) is list and pages and len(pages)<=5000, key + ": missing planned physical pages or HTML bands")
        page_ids=[ident(x,key+" page") for x in pages]
        require(len(set(page_ids))==len(page_ids), key + ": duplicate planned page")
        sections=indexed(row["sections"], key+" planned sections")
        require(sections and any(x.get("role")=="SUBSTANTIVE" for x in sections.values()), key + ": substantive section missing")
        if desk_pdf:
            overview_rows=[section for section in sections.values() if section.get("role")=="EXECUTIVE_OVERVIEW"]
            covers=[section for section in sections.values() if section.get("role")=="COVER"]
            require(len(page_ids)>=2 and len(covers)==1 and covers[0].get("pages")==page_ids[:1],
                    key+": exactly one cover on physical page 1 required")
            require(all(page_ids[0] not in section.get("pages",[]) for section in sections.values() if section is not covers[0]),
                    key+": cover requires its own physical page")
            require(len(overview_rows)==1 and overview_rows[0].get("pages")==page_ids[1:2],
                    key+": exactly one executive overview on physical page 2 required")
            require(all(page_ids[1] not in section.get("pages",[]) for section in sections.values() if section is not overview_rows[0]),
                    key+": executive overview requires its own physical page")
        used_blocks=[]; used_pages=set(); takeaways=[]
        actual_blocks=indexed(outputs[key]["editorial_blocks"],key+" depth rendered blocks")
        for sid, section in sections.items():
            overview=desk_pdf and section.get("role")=="EXECUTIVE_OVERVIEW"
            fields(section, "id role objective takeaway value_kind pages block_ids exception_reason"+(" overview" if overview else ""), sid + " depth section")
            role=choice(section["role"], DEPTH_ROLES|({"EXECUTIVE_OVERVIEW"} if desk_pdf else set()),sid+" role")
            string(section["objective"],sid+" reader objective")
            string(section["takeaway"],sid+" expected reader takeaway")
            used_pages|=ids(section["pages"],page_ids,sid+" page coverage",True)
            block_ids=ids(section["block_ids"],expected[key]["editorial_block_ids"],sid+" block coverage",role in {"SUBSTANTIVE","EXECUTIVE_OVERVIEW"})
            used_blocks.extend(section["block_ids"])
            if role in {"SUBSTANTIVE","EXECUTIVE_OVERVIEW"}:
                choice(section["value_kind"],DEPTH_VALUE,sid+" substantive contribution")
                if overview:
                    require(section["value_kind"]=="DECISION",sid+": overview must support a decision")
                    details=section["overview"]
                    fields(details,"decision figure_ids visual_exception evidence_boundary next_action business_case",sid+" overview plan")
                    for field in ("decision","evidence_boundary","next_action"):
                        string(details[field],sid+" "+field)
                    refs=ids(details["figure_ids"],expected[key]["figure_ids"],sid+" overview figures",True)
                    require(len(refs)<=3,sid+": at most three overview figures")
                    if len(refs)<2: string(details["visual_exception"],sid+" reason fewer than two supported figures")
                    else: require(details["visual_exception"] is None,sid+": unexpected overview visual exception")
                    case=details["business_case"]
                    fields(case,"kind audience subject role pain decision_action claim_ids source_ids",sid+" business case")
                    kind=choice(case["kind"],{"ACTUAL","ILLUSTRATIVE"},sid+" business case evidence class")
                    choice(case["audience"],{"OPERATOR","PRIVATE_EQUITY","INVESTOR"},sid+" audience")
                    for field in ("subject","role","pain","decision_action"):
                        string(case[field],sid+" case "+field)
                    case_claims=ids(case["claim_ids"],expected[key]["claim_ids"],sid+" case claim IDs",True)
                    case_sources=ids(case["source_ids"],canonical_sources,sid+" case source receipts",True)
                    categories={"OBSERVED","REPORTED"} if kind=="ACTUAL" else {"SYNTHETIC","CONCEPTUAL","FORECAST"}
                    linked_sources=set()
                    for cid in case_claims:
                        claim=canonical_claims[cid]
                        require(claim["category"] in categories,sid+": case evidence class conflicts with claim")
                        source_ids=set(claim["source_ids"])
                        if kind=="ACTUAL":
                            require(bool(source_ids),sid+": actual case claim lacks exact source")
                        linked_sources|=source_ids
                    require(case_sources==linked_sources,sid+": case sources must match exact linked claim sources")
                require(any(actual_blocks[bid]["kind"] in {"BODY","CAPTION"} for bid in block_ids),sid+": substantive section cannot be heading/footer only")
                require(section["exception_reason"] is None,sid+": substantive section cannot claim sparse exception")
                takeaways.append(" ".join(section["takeaway"].casefold().split()))
            else:
                require(section["value_kind"] is None,sid+": sparse exception must not be reported as substantive contribution")
                string(section["exception_reason"],sid+" intentional sparse section rationale")
        require(len(set(takeaways))==len(takeaways),key+": repetitive substantive takeaway")
        require(used_pages==set(page_ids),key+": unmapped planned page/band")
        require(len(set(used_blocks))==len(used_blocks) and set(used_blocks)==set(expected[key]["editorial_block_ids"]),key+": exact editorial block coverage required")
        result=observed[key]
        fields(result,"id artifact_sha256 publication_size pages sections baseline_disposition baseline_observation approval_ref"+(" pdf_layout" if is_pdf else ""),key+" depth result")
        require(result["artifact_sha256"]==outputs[key]["artifact_sha256"] and digest(result["artifact_sha256"],key+" exact artifact"),key+": depth artifact digest drift")
        require(result["publication_size"]==row["publication_size"],key+": depth publication size drift")
        disposition=choice(result["baseline_disposition"],{"PRESERVED","IMPROVED","TRADEOFF_ACCEPTED"},key+" depth baseline disposition")
        string(result["baseline_observation"],key+" actual comparison to comparable baseline")
        if disposition=="TRADEOFF_ACCEPTED": string(result["approval_ref"],key+" disclosed depth tradeoff approval")
        else: require(result["approval_ref"] is None,key+": unexpected tradeoff approval")
        seen_pages=indexed(result["pages"],key+" observed pages")
        require(list(seen_pages)==page_ids,key+": actual ordered pages/bands must match frozen inventory")
        for pid,page in seen_pages.items():
            fields(page,"id capture_ref word_count pacing_ok break_observation",pid+" actual page")
            string(page["capture_ref"],pid+" actual publication-size capture")
            require(page["word_count"] is None or type(page["word_count"]) is int and 0<=page["word_count"]<=10**9,pid+": descriptive word count or null")
            require(page["pacing_ok"] is True,pid+": artificial pagination or unresolved pacing")
            string(page["break_observation"],pid+" actual page break or band pacing")
        if is_pdf:
            validate_pdf_layout(row["pdf_layout"],result["pdf_layout"],page_ids,expected[key],outputs[key],key, [p for section in sections.values() if section["role"]=="COVER" for p in section["pages"]])
        seen=indexed(result["sections"],key+" observed sections")
        require(set(seen)==set(sections),key+": exact section observations required")
        for sid, section in seen.items():
            target=sections[sid]
            overview=target["role"]=="EXECUTIVE_OVERVIEW"
            fields(section,"id pages block_ids observation evidence_ref takeaway_supported contribution_substantive non_repetitive sparse_exception_resolved"+(" overview" if overview else ""),sid+" actual depth")
            require(section["pages"]==target["pages"] and section["block_ids"]==target["block_ids"],sid+": actual section coverage differs")
            string(section["observation"],sid+" actual reader takeaway and content observed")
            string(section["evidence_ref"],sid+" actual content/section capture")
            require(section["takeaway_supported"] is True and section["non_repetitive"] is True,sid+": missing takeaway or repetitive filler")
            if overview:
                details=section["overview"]
                fields(details,"figure_ids decision_visible boundary_visible next_action_visible readable_accessible brand_visual_review business_case",sid+" actual executive overview")
                require(details["figure_ids"]==target["overview"]["figure_ids"],sid+": actual overview figures differ from plan")
                require(all(details[field] is True for field in ("decision_visible","boundary_visible","next_action_visible","readable_accessible","brand_visual_review")),
                        sid+": executive overview actual review incomplete")
                case=details["business_case"]
                fields(case,"kind claim_ids source_ids case_label_visible role_pain_action_visible source_and_evidence_boundary_checked",sid+" actual business case")
                planned_case=target["overview"]["business_case"]
                require(all(case[field]==planned_case[field] for field in ("kind","claim_ids","source_ids")),
                        sid+": actual business case evidence differs from plan")
                require(all(case[field] is True for field in ("case_label_visible","role_pain_action_visible","source_and_evidence_boundary_checked")),
                        sid+": actual business case review incomplete")
            if target["role"] in {"SUBSTANTIVE","EXECUTIVE_OVERVIEW"}:
                require(section["contribution_substantive"] is True and section["sparse_exception_resolved"] is None,sid+": no substantive worked example, decision, evidence or action")
            else:
                require(section["sparse_exception_resolved"] is True and section["contribution_substantive"] is None,sid+": unexplained sparse exception")

def validate(manifest, expected_plan_sha256, publication_depth=False, desk_research_pdf=False):
    fields(manifest, "schema plan sources metrics claims figures outputs glossary" + (" publication_depth" if "publication_depth" in manifest else ""), "manifest")
    require(manifest["schema"] == SCHEMA, "unknown schema")
    plan = manifest["plan"]
    fields(plan, "revision as_of canonical_sha256 canonical_output_id outputs" + (" publication_depth" if "publication_depth" in plan else ""), "plan")
    require(type(plan["revision"]) is str and re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", plan["revision"]), "invalid revision")
    as_of = iso_date(plan["as_of"], "as_of")
    require(canonical_hash(plan) == digest(expected_plan_sha256, "expected plan"), "plan digest mismatch")
    canonical = {k: manifest[k] for k in ("sources", "metrics", "claims", "figures", "glossary")}
    require(canonical_hash(canonical) == digest(plan["canonical_sha256"], "canonical evidence snapshot"), "canonical evidence snapshot drift")
    sources = indexed(manifest["sources"], "sources")
    for s in sources.values():
        fields(s, "id url locator revision sha256 published accessed", "source")
        source_url(s["url"]); string(s["locator"], "source locator"); string(s["revision"], "source revision")
        digest(s["sha256"], "source snapshot")
        require(iso_date(s["published"], "published") <= iso_date(s["accessed"], "accessed") <= as_of,
                "source dates out of order")
    metrics = indexed(manifest["metrics"], "metrics")
    for key, m in metrics.items():
        fields(m, "id label definition status value unit currency population period aggregation sample_coverage exclusions uncertainty source_ids input_sha256 derivation unknown_reason", key)
        for n in ("label", "definition", "population", "period", "aggregation", "exclusions", "uncertainty"):
            string(m[n], key + " " + n)
        unit(m); choice(m["status"], STATES - {"CONCEPTUAL"}, key + " status")
        coverage = m["sample_coverage"]
        fields(coverage, "eligible observed missing unknown_reason", key + " coverage")
        counts = [coverage[n] for n in ("eligible", "observed", "missing")]
        if all(v is None for v in counts):
            string(coverage["unknown_reason"], key + " unknown coverage")
        else:
            require(all(type(v) is int and 0 <= v <= 10**12 for v in counts) and counts[0] == counts[1] + counts[2]
                    and coverage["unknown_reason"] is None, key + ": sample coverage mismatch")
        ids(m["source_ids"], sources, key + " source IDs", nonempty=m["status"] in {"OBSERVED", "REPORTED", "INFERRED"})
        d = m["derivation"]
        if m["status"] == "UNKNOWN":
            require(m["value"] is None and m["input_sha256"] is None and d is None, key + ": unknown cannot carry numeric evidence")
            string(m["unknown_reason"], key + " unknown reason")
            continue
        require(m["unknown_reason"] is None, key + ": unexpected unknown reason")
        val = number(m["value"], key); digest(m["input_sha256"], key + " input snapshot")
        if m["unit"] == "count":
            require(val >= 0 and val == val.to_integral_value(), key + ": invalid count")
        fields(d, "kind numerator denominator numerator_unit denominator_unit rounding_places fx_currency fx_date fx_source_id", key + " derivation")
        kind = choice(d["kind"], {"DIRECT", "RATIO", "PERCENT", "PERCENTAGE_POINT", "FX"}, key)
        places = d["rounding_places"]
        require(type(places) is int and 0 <= places <= 8, key + ": invalid rounding")
        if kind != "FX":
            require(all(d[n] is None for n in ("fx_currency", "fx_date", "fx_source_id")), key + ": stray FX metadata")
        if kind == "DIRECT":
            require(all(d[n] is None for n in ("numerator", "denominator", "numerator_unit", "denominator_unit")), key + ": direct derivation has operands")
            continue
        a = number(d["numerator"], key + " numerator"); b = number(d["denominator"], key + " denominator")
        nu = string(d["numerator_unit"], key + " numerator unit", 100)
        du = string(d["denominator_unit"], key + " denominator unit", 100)
        with localcontext() as ctx:
            ctx.prec = 50
            if kind == "PERCENTAGE_POINT":
                require(m["unit"] == "percentage_point" and nu == du == "percent" and
                        0 <= a <= 100 and 0 <= b <= 100, key + ": percentage-point operands must be percents")
                expected = a - b
            elif kind == "FX":
                require(m["unit"] == "currency" and b > 0 and type(d["fx_currency"]) is str and
                        re.fullmatch(r"[A-Z]{3}", d["fx_currency"]) is not None and
                        d["fx_currency"] != m["currency"] and nu == d["fx_currency"] and
                        du == m["currency"] + "/" + d["fx_currency"] and d["fx_source_id"] in sources and
                        d["fx_source_id"] in m["source_ids"] and iso_date(d["fx_date"], "FX date") <= as_of,
                        key + ": invalid FX scope or rate")
                expected = a * b
            else:
                require(b > 0, key + ": denominator must be positive")
                if kind == "PERCENT":
                    require(m["unit"] == "percent" and nu == du and 0 <= a <= b, key + ": invalid percent semantics")
                    expected = a / b * 100
                else:
                    require(m["unit"] in {"ratio", "currency_per_unit"} and
                            (m["unit"] != "currency_per_unit" or nu == m["currency"]), key + ": ratio unit mismatch")
                    expected = a / b
            require(val == expected.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN), key + ": derivation mismatch")
    claims = indexed(manifest["claims"], "claims")
    superseded, unresolved, holds = set(), set(), []
    for key, c in claims.items():
        fields(c, "id text qualification category source_ids metric_ids contradictions resolution supersedes correction_reason", key)
        string(c["text"], key + " text"); string(c["qualification"], key + " qualification")
        choice(c["category"], STATES, key + " category")
        ids(c["source_ids"], sources, key + " sources", c["category"] in {"OBSERVED", "REPORTED", "INFERRED"})
        refs = ids(c["metric_ids"], metrics, key + " metrics")
        for metric_id in refs:
            require(metrics[metric_id]["status"] == c["category"], key + ": metric/claim evidence category mismatch")
        conflicts = ids(c["contradictions"], sources, key + " contradictions")
        if conflicts:
            if c["resolution"] is None:
                unresolved.add(key)
            else:
                string(c["resolution"], key + " contradiction resolution")
        else:
            require(c["resolution"] is None, key + ": stray contradiction resolution")
        old = c["supersedes"]
        if old is not None:
            require(old in claims and old != key and old not in superseded, key + ": invalid/forked correction")
            superseded.add(old)
            string(c["correction_reason"], key + " correction reason")
        else:
            require(c["correction_reason"] is None, key + ": unexpected correction reason")
    for key in claims:
        trail, cur = set(), key
        while cur is not None:
            require(cur not in trail, key + ": correction cycle")
            trail.add(cur); cur = claims[cur]["supersedes"]
    figures = indexed(manifest["figures"], "figures")
    for key, f in figures.items():
        fields(f, "id number label source_asset_sha256 rights_id claim_ids", key)
        string(f["number"], "figure number", 100); string(f["label"], "figure evidence label", 160); digest(f["source_asset_sha256"], "figure source asset")
        string(f["rights_id"], "figure rights")
        ids(f["claim_ids"], claims, key + " claims")
    require(len(set(f["number"] for f in figures.values())) == len(figures), "duplicate canonical figure numbers")
    expected = indexed(plan["outputs"], "planned outputs")
    outputs = indexed(manifest["outputs"], "actual outputs")
    require(expected and set(expected) == set(outputs), "missing/extra output")
    primary_id = ident(plan["canonical_output_id"], "canonical output ID")
    require(primary_id in expected and expected[primary_id].get("format") in {"ARTICLE", "PDF", "DECK"}
            and expected[primary_id].get("mode") == "FULL", "canonical article/PDF/deck must be planned as FULL")
    primary_claims = ids(expected[primary_id].get("claim_ids"), claims, "canonical claims")
    primary_figures = ids(expected[primary_id].get("figure_ids"), figures, "canonical figures")
    live_claims = set(claims) - superseded
    for key, p in expected.items():
        fields(p, "id format mode locale cta claim_ids figure_ids editorial_block_ids", key)
        fmt = choice(p["format"], FORMATS, key)
        mode = choice(p["mode"], {"FULL", "EXCERPT"}, key + " mode")
        require(type(p["locale"]) is str and re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", p["locale"]), key + ": invalid locale tag")
        if p["cta"] is not None: source_url(p["cta"], allow_fragment=True)
        pc = ids(p["claim_ids"], claims, key + " planned claims")
        pf = ids(p["figure_ids"], figures, key + " planned figures")
        require((pc == primary_claims and pf == primary_figures) if mode == "FULL" else
                (pc <= primary_claims and pf <= primary_figures), key + ": canonical FULL/EXCERPT parity mismatch")
        if pc - live_claims:
            holds.append((key, "STALE_CLAIM"))
        if pc & unresolved:
            holds.append((key, "UNRESOLVED_CONTRADICTION"))
        if any(set(figures[i]["claim_ids"]) - live_claims for i in pf):
            holds.append((key, "STALE_FIGURE"))
        require(all(set(figures[i]["claim_ids"]) <= pc for i in pf), key + ": figure claim not included in output")
        o = outputs[key]
        fields(o, "id revision as_of format mode locale cta artifact_sha256 status reason claims figures semantic editorial_blocks reviewed_warning_reasons", key)
        for n in ("format", "mode", "locale", "cta"):
            require(o[n] == p[n], key + ": output " + n + " differs")
        require(o["revision"] == plan["revision"] and o["as_of"] == plan["as_of"], key + ": stale artifact revision/date")
        choice(o["status"], {"PASS", "HOLD", "UNKNOWN", "NOT_RUN"}, key)
        if o["status"] != "PASS":
            string(o["reason"], key + " reason")
            holds.append((key, "OUTPUT_" + o["status"]))
            if o["artifact_sha256"] is not None: digest(o["artifact_sha256"], key)
            continue
        require(o["reason"] is None, key + ": reason on PASS")
        digest(o["artifact_sha256"], key + " exact artifact")
        oc = indexed(o["claims"], key + " observed claims")
        require(set(oc) == pc, key + ": claim parity mismatch")
        for cid, observed in oc.items():
            fields(observed, "id category rendered_text qualification source_ids values", cid)
            c = claims[cid]
            require(observed["category"] == c["category"] and observed["qualification"] == c["qualification"], key + ": claim evidence/qualification drift")
            string(observed["rendered_text"], cid + " rendered claim")
            require(ids(observed["source_ids"], sources, cid + " output source IDs") == set(c["source_ids"]), key + ": claim source parity mismatch")
            mv = indexed(observed["values"], cid + " metrics")
            require(set(mv) == set(c["metric_ids"]), key + ": metric inventory drift")
            for mid, v in mv.items():
                fields(v, "id value unit currency label rendered_label fx_original_currency fx_date", mid)
                string(v["rendered_label"], "declared rendered metric label", 160)
                m = metrics[mid]
                if m["value"] is not None: number(v["value"], "observed canonical metric")
                fx = m["derivation"] if m["derivation"] and m["derivation"]["kind"] == "FX" else None
                require(v["fx_original_currency"] == (fx["fx_currency"] if fx else None) and
                        v["fx_date"] == (fx["fx_date"] if fx else None), key + ": FX original-currency/date parity drift")
                require(v["value"] == m["value"] and v["unit"] == m["unit"] and
                        v["currency"] == m["currency"] and v["label"] == m["label"], key + ": locale/metric canonical value or label drift")
        of = indexed(o["figures"], key + " figures")
        require(set(of) == pf, key + ": figure parity mismatch")
        for fid, f in of.items():
            fields(f, "id number label source_asset_sha256 rights_id derivative_sha256", fid)
            require(all(f[n] == figures[fid][n] for n in ("number", "label", "source_asset_sha256", "rights_id")), key + ": figure identity/rights drift")
            digest(f["derivative_sha256"], "derivative asset")
        require(type(o["semantic"]) is dict and set(o["semantic"]) == SEMANTIC[fmt], key + ": semantic inventory mismatch")
        for check, result in o["semantic"].items():
            fields(result, "status evidence_sha256 reason", check)
            state = choice(result["status"], {"PASS", "HOLD", "UNKNOWN", "NA"}, check)
            if state == "PASS":
                digest(result["evidence_sha256"], check + " declared proof")
                require(result["reason"] is None, check + ": reason on PASS")
            else:
                require(result["evidence_sha256"] is None, check + ": evidence digest on unobserved check")
                string(result["reason"], check + " reason")
                allowed_na = state == "NA" and check in OPTIONAL_NA and not (check == "chart_equivalent" and pf)
                if not allowed_na and not (state == "UNKNOWN" and check == "indexing"):
                    holds.append((key, check + "_" + state))
        block_ids = indexed(o["editorial_blocks"], key + " editorial blocks")
        require(ids(p["editorial_block_ids"], block_ids, key + " planned editorial block IDs", True) == set(block_ids), key + ": editorial block inventory mismatch")
        warnings = editorial_warnings(o["editorial_blocks"], manifest["glossary"])
        reasons = o["reviewed_warning_reasons"]
        require(type(reasons) is dict and set(reasons) <= {a + ":" + b for a,b in warnings}, key + ": invalid warning disposition")
        for a, b in warnings:
            w = a + ":" + b
            if w not in reasons:
                holds.append((key, w))
            else:
                string(reasons[w], "reviewed warning reason")
    validate_publication_depth(plan, manifest, expected, outputs, publication_depth, desk_research_pdf)
    return sorted(set(holds))

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    parser.add_argument("--expected-plan-sha256", required=True)
    parser.add_argument("--publication-depth", action="store_true", help="Require full publication depth and pacing observation.")
    parser.add_argument("--operating-desk-research-pdf", action="store_true", help="Require the branded executive overview profile for every FULL PDF in this research release.")
    args = parser.parse_args(argv)
    try:
        with Path(args.manifest).open("rb") as f:
            manifest = read(f.read(MAX_BYTES + 1))
        holds = validate(manifest, args.expected_plan_sha256, args.publication_depth, args.operating_desk_research_pdf)
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError, RecursionError) as exc:
        print(json.dumps({"status": "HOLD", "error": str(exc)}))
        return 2
    print(json.dumps({"status": "HOLD" if holds else "STRUCTURE_CONSISTENT", "holds": holds,
                      "boundary": "Declared editorial evidence only; not source/accessibility/indexing/release proof."}))
    return 2 if holds else 0

if __name__ == "__main__":
    sys.exit(main())
