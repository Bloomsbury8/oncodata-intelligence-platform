"""Run from any directory: python3 docs/design/test_design.py."""
import json
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET
import generate as g

NS = {"s": "http://www.w3.org/2000/svg"}


class DesignTests(unittest.TestCase):
    def test_artifacts_match_sources(self):
        for path, content in g.outputs().items():
            with self.subTest(path=path.name):
                self.assertEqual(path.read_text(), content)

    def test_every_svg_has_source(self):
        source_stems={p.stem for p in (g.HERE/"diagrams").glob("*.json")}
        svg_stems={p.stem for p in (g.DOCS/"figures").glob("*.svg")}
        self.assertEqual(source_stems, svg_stems)

    def test_cards_expand_for_longer_content(self):
        short={"title":"Datos","body":"Modelo","role":"storage"}
        long={**short,"body":"Modelo de datos, entidades, correspondencias y metadatos. "*8}
        a,b=g.card_layout(short,340),g.card_layout(long,340)
        self.assertGreater(b["height"],a["height"])
        for line in b["body"]:
            self.assertLessEqual(g.measure(line,b["body_size"]),340-2*g.S["paddingX"])

    def test_flow_rejects_bad_edges(self):
        spec={"type":"flow","title":"Test","description":"Test",
              "nodes":{"a":{"title":"A","role":"input"},"b":{"title":"B","role":"analysis"}},
              "rows":[["a"],["b"]],"edges":[["a","missing"]]}
        with self.assertRaises(ValueError):g.flow(spec)

    def test_generated_svg_text_and_refs(self):
        for path in (g.DOCS/"figures").glob("*.svg"):
            with self.subTest(path=path.name):
                tree=ET.parse(path);root=tree.getroot()
                self.assertEqual(root.get("role"),"img")
                self.assertTrue(root.get("aria-label") or root.get("aria-labelledby"))
                ids=[e.get("id") for e in root.iter() if e.get("id")]
                self.assertEqual(len(ids),len(set(ids)))
                for e in root.iter():
                    for v in e.attrib.values():
                        if v.startswith("url(#"):self.assertIn(v[5:-1],ids)
                for e in root.findall(".//s:text",NS):
                    self.assertGreaterEqual(float(e.get("font-size")), min(g.S["fontSizes"].values()))
                    self.assertTrue("".join(e.itertext()))

    def test_html_labels_match_svg_without_svg_text(self):
        class TextParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.parts=[]
                self.tags=[]
            def handle_data(self,data):
                self.parts.append(data)
            def handle_starttag(self,tag,attrs):
                self.tags.append(tag)
                if tag in {"div","br"}: self.parts.append(" ")
        fragments=json.loads((g.HERE/"diagram-fragments.json").read_text())
        self.assertEqual(set(fragments),{p.stem for p in (g.DOCS/"figures").glob("*.svg")})
        for name,fragment in fragments.items():
            with self.subTest(diagram=name):
                root=ET.parse(g.DOCS/"figures"/(name+".svg"))
                original=" ".join("".join(e.itertext()) for e in root.findall(".//s:text",NS))
                parser=TextParser()
                parser.feed(fragment)
                self.assertEqual(Counter(original.split()),Counter("".join(parser.parts).split()))
                self.assertNotIn("text",parser.tags)
                self.assertIn('translate="yes"',fragment)

    def test_technical_typography_preserves_text_and_boundaries(self):
        from technical_type import runs
        text = "MySQL, Cell Model Passports y API; no rapid ni APIextra."
        parts = list(runs(text))
        self.assertEqual("".join(t for t, _ in parts), text)
        self.assertEqual([t for t, mono in parts if mono],
                         ["MySQL", "Cell Model Passports", "API"])

    def test_specs_use_palette_references(self):
        def walk(data):
            if isinstance(data,dict):
                for key,val in data.items():
                    if key in {"fill","stroke","flood-color"} and isinstance(val,str):
                        self.assertFalse(val.startswith("#"),"Literal palette in diagram")
                    walk(val)
            elif isinstance(data,list):
                for val in data:walk(val)
        for path in (g.HERE/"diagrams").glob("*.json"):walk(json.loads(path.read_text()))


if __name__=="__main__":unittest.main(verbosity=2)
