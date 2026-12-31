"""Fictional receipts for actual-PDF pagination policy; not a PDF renderer."""
import unittest
from tests import test_publication_depth as depth


def pdf(m, observed=False):
    return next(x for x in (m if observed else m["plan"])["publication_depth"]["outputs"] if x["id"] == "PRINT")


def table(m, split=False, long=False):
    plan=pdf(m)["pdf_layout"]; actual=pdf(m, True)["pdf_layout"]
    rows=[f"ROW{i}" for i in range(1,9)]
    plan["tables"]=[dict(id="T1", row_ids=rows, fits_one_page=not long,fit_evidence_ref="fictional measurement at approved size",
                         continuation_reason="Too tall at approved type and margins" if long else None)]
    groups=[rows[:1],rows[1:]] if split else ([rows[:4],rows[4:]] if long else [rows])
    actual["tables"]=[dict(id="T1",fragments=[
        dict(page_id=f"PAGE{i+2}",row_ids=group,header_visible=True,
             continuation_visible=i>0, readable=True,capture_ref=f"fictional page {i+2}")
        for i,group in enumerate(groups)])]
    out=next(x for x in m["outputs"] if x["id"]=="PRINT")
    out["semantic"]["tables"].update(status="PASS", evidence_sha256="2"*64, reason=None)


class PDFLayout(unittest.TestCase):
    def setUp(self):
        self.depth=depth.Depth()
    def pass_(self, mutate=lambda m:None):
        result=self.depth.cli(mutate)
        self.assertEqual(result[0],0,result)
    def hold(self, mutate, message=None):
        result=self.depth.cli(mutate)
        self.depth.hold(result)
        if message:self.assertIn(message,result[1]["error"])
    def test_missing_layout_is_hold(self):
        def missing(m):
            for observed in (False,True):pdf(m,observed).pop("pdf_layout",None)
        self.hold(missing)
    def test_compact_intact_and_split_regression(self):
        self.pass_(table)
        self.hold(lambda m:table(m,split=True),"compact table")
        def unknown_fit(m):
            table(m);pdf(m)["pdf_layout"]["tables"][0]["fits_one_page"]=None
        self.hold(unknown_fit,"measured one-page fit")
        def false_fit(m):
            table(m);pdf(m)["pdf_layout"]["tables"][0].update(fits_one_page=False,continuation_reason="Claimed oversized")
        self.hold(false_fit,"oversized table continuation")
    def test_long_continuation_and_one_row_fragment(self):
        self.pass_(lambda m:table(m,long=True))
        self.hold(lambda m:table(m,split=True,long=True),"orphan")
        def final_orphan(m):
            table(m,long=True);f=pdf(m,True)["pdf_layout"]["tables"][0]["fragments"]
            f[0]["row_ids"]+=f[1]["row_ids"][:-1];f[1]["row_ids"]=f[1]["row_ids"][-1:]
        self.hold(final_orphan,"orphan")
    def test_missing_or_wrong_final_rows(self):
        for attack in ("missing","duplicate","out_of_order","bad_page","same_page","no_header","no_continuation","unreadable"):
            def mutate(m):
                table(m,long=True);f=pdf(m,True)["pdf_layout"]["tables"][0]["fragments"]
                if attack=="missing":f[1]["row_ids"].pop()
                elif attack=="duplicate":f[1]["row_ids"][0]=f[0]["row_ids"][0]
                elif attack=="out_of_order":f[1]["row_ids"].reverse()
                elif attack=="bad_page":f[1]["page_id"]="NONEXISTENT"
                elif attack=="same_page":f[1]["page_id"]=f[0]["page_id"]
                elif attack=="no_header":f[1]["header_visible"]=False
                elif attack=="no_continuation":f[1]["continuation_visible"]=False
                else:f[0]["readable"]=False
            with self.subTest(attack=attack):self.hold(mutate)
    def test_cover_render_receipt_required(self):
        def omitted(m):
            pdf(m,True)["pdf_layout"].pop("cover_renders",None)
        self.hold(omitted)
    def test_cover_cross_renderer_and_target_viewer(self):
        def cover(m):
            return pdf(m,True)["pdf_layout"]["cover_renders"][0]
        self.pass_() # Explicitly unavailable intended viewer, no reported viewer mismatch.
        for attack in ("one_engine","duplicate_engine","pink_cast","unknown_engine_version","unknown_capture","raster_text","bad_cover_page"):
            def mutate(m):
                c=cover(m)
                if attack=="one_engine":c["renderers"].pop()
                elif attack=="duplicate_engine":c["renderers"][1]["engine"]=c["renderers"][0]["engine"].upper()
                elif attack=="pink_cast":c["renderers"][1]["palette_matches"]=False
                elif attack=="unknown_engine_version":c["renderers"][1]["version"]=""
                elif attack=="unknown_capture":c["renderers"][1]["capture_ref"]=""
                elif attack=="raster_text":c["text_selectable"]=False
                else:c["id"]="PAGE2"
            with self.subTest(attack=attack):self.hold(mutate)
        def corrected(m):
            c=cover(m)
            c.update(compositing_mismatch=True,viewer_disagreed=True,background_treatment="OPAQUE_DEVICE_RGB",
                     background_only=True,opaque_rgb_verified=True)
            c["intended_viewer"].update(status="CONFIRMED",palette_matches=True,evidence_ref="fictional readback of exact final candidate")
        self.pass_(corrected)
        for attack in ("still_native","flattened_whole_cover","unproved_opaque_rgb","unavailable_reported_viewer","viewer_still_pink","viewer_disagreement_not_recorded"):
            def mutate(m):
                corrected(m);c=cover(m)
                if attack=="still_native":c.update(background_treatment="NATIVE",background_only=None,opaque_rgb_verified=None)
                elif attack=="flattened_whole_cover":c["background_only"]=False
                elif attack=="unproved_opaque_rgb":c["opaque_rgb_verified"]=False
                elif attack=="unavailable_reported_viewer":c["intended_viewer"].update(status="UNAVAILABLE",palette_matches=None)
                elif attack=="viewer_still_pink":c["intended_viewer"]["palette_matches"]=False
                else:c["compositing_mismatch"]=False
            with self.subTest(attack=attack):self.hold(mutate)
    def test_inventory_palette_and_visual_scope(self):
        self.pass_()
        for key in ("inventory_checked","palette_checked","type_and_content_preserved"):
            with self.subTest(key=key):self.hold(lambda m:pdf(m,True)["pdf_layout"].update({key:False}))
        def omitted(m):
            table(m);pdf(m)["pdf_layout"]["tables"]=[];pdf(m,True)["pdf_layout"]["tables"]=[]
        self.hold(omitted,"table inventory")
        def visual(m,actual_kind="CONCEPT",label=True):
            p=pdf(m)["pdf_layout"];r=pdf(m,True)["pdf_layout"]
            p["product_visuals"]=[dict(id="F1",kind="CONCEPT",scope="Illustrative proposal, not deployed",evidence_ref="fictional design source")]
            r["product_visuals"]=[dict(id="F1",kind=actual_kind,scope_label_visible=label,evidence_checked=True,capture_ref="fictional visual")]
        self.pass_(visual);self.hold(lambda m:visual(m,"ACTUAL"));self.hold(lambda m:visual(m,label=False))

if __name__=="__main__": unittest.main()
