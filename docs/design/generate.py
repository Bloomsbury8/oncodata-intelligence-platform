#!/usr/bin/env python3
"""Compile OncoData design tokens and declarative diagrams (Python standard library)."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from html_diagrams import render_html
from technical_type import runs, SCALE

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
TOKENS = json.loads((HERE / "tokens.json").read_text())
CSS = TOKENS["css"]
S = dict(TOKENS["svg"])
METRICS = json.loads((HERE / "font-metrics.json").read_text())


def value(key):
    v = CSS[key]
    return value(v[1:]) if v.startswith("$") else v


# SVGs are self-contained images and cannot inherit HTML CSS. Resolve their
# shared typography and frame radius from exactly the same document tokens.
S.update(radius=float(value("radius-card").removesuffix("px")),
         fontFamily=value("font-sans"), monoFamily=value("font-mono"))


def element(parent, name, **attrs):
    result = ET.Element(name, {k.replace("_", "-"): str(v) for k, v in attrs.items()})
    if parent is not None:
        parent.append(result)
    return result


def text(parent, content, x, y, size, weight=400, color="ink-primary", anchor="middle"):
    node = element(parent, "text", x=x, y=y, text_anchor=anchor,
                   font_family=S["fontFamily"], font_size=size, font_weight=weight,
                   fill=value(color))
    style_svg_text(node, content)
    return node


def style_svg_text(node, content):
    """Add inline SVG typography while preserving the original text verbatim."""
    if node.get("font-family") == S["monoFamily"]:
        node.text = content
        return
    previous = None
    for segment, mono in runs(content):
        if mono:
            previous = ET.SubElement(node, "tspan", {
                "font-family": S["monoFamily"],
                "font-size": f"{SCALE * 100:g}%"
            })
            previous.text = segment
        elif previous is None:
            node.text = (node.text or "") + segment
        else:
            previous.tail = (previous.tail or "") + segment


def measure(content, size, weight=400):
    """Conservative Inter advance-width calculation; no platform font dependency."""
    metrics = METRICS["bold" if weight >= 600 else "regular"]
    return sum(len(t) * .60 * SCALE if mono else sum(metrics.get(c, .95) for c in t)
               for t, mono in runs(content)) * size * 1.055


def wrap(content, width, size, weight=400):
    lines, line = [], ""
    for word in content.split():
        if measure(word, size, weight) > width:
            raise ValueError(f"Unbreakable label exceeds card width: {word}")
        new = (line + " " + word).lstrip()
        if line and measure(new, size, weight) > width:
            lines.append(line)
            line = word
        else:
            line = new
    return lines + ([line] if line else [])


def frame(parent, ident, box, role, band, variant="header", shadow_id="card-shadow"):
    """Reusable SVG card frame: presentation controlled exclusively by tokens."""
    x, y, w, h = box
    color = value(TOKENS["roles"][role])
    geo = dict(x=x, y=y, width=w, height=h, rx=S["radius"])
    element(parent, "rect", **geo, fill=value("bg-card"), stroke=value("border-card"),
            stroke_width=S["strokeWidth"], filter=f"url(#{shadow_id})")
    clip = element(parent, "clipPath", id=ident)
    element(clip, "rect", **geo)
    if variant == "step":
        element(parent, "rect", x=x, y=y, width=band, height=h, fill=color,
                clip_path=f"url(#{ident})")
        element(parent, "rect", x=x+band, y=y, width=w-band, height=4, fill=color,
                clip_path=f"url(#{ident})")
    else:
        element(parent, "rect", x=x, y=y, width=w, height=band, fill=color,
                clip_path=f"url(#{ident})")
        element(parent, "line", x1=x, y1=y+band, x2=x+w, y2=y+band,
                stroke=value("ink-deep"), stroke_opacity=".16", clip_path=f"url(#{ident})")
    element(parent, "rect", **geo, fill="none", stroke=value("border-card"), stroke_width=1)


def card_layout(node, width):
    """Size a card from its content; headings and body wrap independently."""
    title_size, body_size = (S["fontSizes"][name] for name in ("card-title", "body"))
    title = wrap(node["title"], width-2*S["paddingX"], title_size, 700)
    body = wrap(node.get("body", ""), width-2*S["paddingX"], body_size)
    title_line = title_size*S["titleLineHeight"]
    body_line = body_size*S["bodyLineHeight"]
    band = round(len(title)*title_line + 10)
    height = round(band + max(1, len(body))*body_line + 2*S["paddingY"])
    return dict(title=title, body=body, band=band, height=height,
                title_size=title_size, body_size=body_size, title_line=title_line, body_line=body_line)


def draw_card(root, ident, node, box, layout):
    x,y,w,h = box
    l=layout
    frame(root, "card-"+ident, box, node["role"], l["band"])
    dark = node["role"] in ("neutral", "compute")
    for i, line in enumerate(l["title"]):
        text(root, line, x+w/2, y+5+l["title_size"]*.85+(i*l["title_line"]),
             l["title_size"], 700, "d-fg" if dark else "ink-deep")
    start = y+l["band"]+(h-l["band"]-len(l["body"])*l["body_line"])/2+l["body_size"]
    for i, line in enumerate(l["body"]):
        text(root, line, x+w/2, round(start+i*l["body_line"],2), l["body_size"])


def svg_root(width, height, **attrs):
    return element(None, "svg", xmlns="http://www.w3.org/2000/svg",
                   viewBox=f"0 0 {width} {height}", width="100%", role="img", **attrs)


def shadow(parent, ident="card-shadow"):
    node=element(parent,"filter",id=ident,x="-6%",y="-6%",width="112%",height="118%")
    element(node,"feDropShadow",dx=0,dy=S["shadow"]["dy"],stdDeviation=S["shadow"]["blur"],
            flood_color=value("ink-primary"),flood_opacity=S["shadow"]["opacity"])


def flow(spec):
    nodes=spec["nodes"]; rows=spec["rows"]
    ids=[n for r in rows for n in r]
    if len(ids)!=len(set(ids)) or set(ids)!=set(nodes):raise ValueError("Invalid row membership")
    width=S["width"]; y=61; placed={}; positions={}
    for ri,row in enumerate(rows):
        if not row:raise ValueError("Empty row")
        w=spec.get("singleWidth",S["singleWidth"]) if len(row)==1 else (width-2*S["margin"]-(len(row)-1)*S["columnGap"])/len(row)
        layouts=[card_layout(nodes[n],w) for n in row]
        h=max(l["height"] for l in layouts)
        left=(width-(len(row)*w+(len(row)-1)*S["columnGap"]))/2
        for j,(n,l) in enumerate(zip(row,layouts)):
            placed[n]=((round(left+j*(w+S["columnGap"]),2),y,round(w,2),h),l)
            positions[n]=ri
        y+=h+spec.get("rowGap",S["rowGap"])
    height=y-spec.get("rowGap",S["rowGap"])+20+(36 if spec.get("footer") else 0)
    root=svg_root(width,height,aria_labelledby="title description")
    element(root,"title",id="title").text=spec["title"]
    element(root,"desc",id="description").text=spec["description"]
    defs=element(root,"defs");shadow(defs)
    marker=element(defs,"marker",id="arrow",viewBox="0 0 10 10",refX="8.5",refY=5,
                   markerWidth="6.5",markerHeight="6.5",orient="auto-start-reverse")
    element(marker,"path",d="M 0 1.3 L 9 5 L 0 8.7 z",fill=value("ink-muted"))
    element(root,"rect",x=0,y=0,width=width,height=height,fill=value("bg-canvas"))
    title_size=S["fontSizes"]["diagram-title"]
    if measure(spec["title"],title_size,700)>width-2*S["margin"]:raise ValueError("Diagram title too long")
    text(root,spec["title"],width/2,33,title_size,800)
    # Adjacent-row orthogonal routing. Deduplicate shared trunks/branches.
    links=spec["edges"]; segments=set(); identity=spec.get("edgeStyle")=="identity"
    def segment(a,b,arrow=False):
        if a==b:return
        key=(a,b,arrow)
        if key in segments:return
        segments.add(key)
        attrs={"stroke_dasharray":"6 6"} if identity else {}
        if arrow and not identity:attrs["marker_end"]="url(#arrow)"
        element(root,"path",d=f"M {a[0]} {a[1]} L {b[0]} {b[1]}",
                fill="none",stroke=value("ink-muted"),stroke_width=S["lineWidth"],**attrs)
    for a,b in links:
        if a not in nodes or b not in nodes or positions[b]!=positions[a]+1:
            raise ValueError(f"Edges must connect declared adjacent rows: {a}, {b}")
        x,y,w,h=placed[a][0]; xx,yy,ww,hh=placed[b][0]; ax=x+w/2; bx=xx+ww/2
        if ax==bx:segment((ax,y+h),(bx,yy),True)
        else:
            mid=(y+h+yy)/2
            segment((ax,y+h),(ax,mid)); segment((ax,mid),(bx,mid)); segment((bx,mid),(bx,yy),True)
    for n in ids:draw_card(root,n,nodes[n],*placed[n])
    if spec.get("footer"):text(root,spec["footer"],width/2,height-18,S["fontSizes"]["label"],500,"ink-muted")
    return root


def resolve(v):
    if v.startswith("$"):return value(v[1:])
    if v=="@sans":return S["fontFamily"]
    if v=="@mono":return S["monoFamily"]
    if v.startswith("@"):return S["fontSizes"][v[1:]]
    return v


def scene_element(parent, obj):
    if obj.get("component")=="frame":
        frame(parent,obj["id"],obj["box"],obj["accent"],obj["band"],obj["variant"],obj["shadowId"])
        return
    attrs={k:resolve(v) for k,v in obj.get("attrs",{}).items()}
    # A single shadow component applies across both layout types.
    if obj["tag"]=="filter" and any(x["tag"]=="feDropShadow" for x in obj.get("children",[])):
        shadow(parent,attrs["id"]);return
    node=ET.SubElement(parent,obj["tag"],{k:str(v) for k,v in attrs.items()})
    if "text" in obj:
        if obj["tag"] == "text": style_svg_text(node, obj["text"])
        else: node.text=obj["text"]
    for child in obj.get("children",[]):scene_element(node,child)


def scene(spec):
    _,_,w,h=spec["viewBox"].split()
    root=svg_root(w,h,aria_label=spec["label"])
    for obj in spec["elements"]:scene_element(root,obj)
    return root


def diagram(spec):
    root={"flow":flow,"scene":scene}[spec["type"]](spec)
    # XML whitespace within mixed text/tspan content is significant.
    def indent(node, depth=0):
        if node.tag == "text" or not len(node):
            return
        if not node.text or not node.text.strip():
            node.text = "\n" + "  " * (depth+1)
        for i, child in enumerate(node):
            indent(child, depth+1)
            if not child.tail or not child.tail.strip():
                child.tail = "\n" + "  " * (depth if i==len(node)-1 else depth+1)
    indent(root)
    return '<!-- Generated by design/generate.py; edit design/diagrams and tokens.json. -->\n'+ET.tostring(root,encoding="unicode")+"\n"


def scss():
    defaults={"body-bg":"bg-canvas","body-color":"ink-body","primary":"d-purple-ink","link-color":"d-cyan-ink",
              "link-hover-color":"d-pink-ink","font-family-sans-serif":"font-sans","font-family-monospace":"font-mono",
              "font-size-root":"root-font","line-height-base":"body-leading","headings-color":"ink-primary",
              "border-color":"border-light","sidebar-bg":"bg-sidebar","sidebar-fg":"ink-muted","code-color":"d-purple-ink",
              "code-block-bg":"d-dark","code-block-border-left":"d-purple"}
    out=["// Generated by design/generate.py. Edit design/tokens.json.","/*-- scss:defaults --*/"]
    out += [f"${k}: {value(v)};" for k,v in defaults.items()]
    out += ["$font-size-base: 1rem;","$headings-font-weight: 700;","$border-radius: .4rem;","/*-- scss:rules --*/",":root {"]
    out += [f"  --{k}: {value(k)};" for k in CSS]
    out += ["}","$editorial-accents: ("+", ".join(TOKENS["rotation"])+");",
            "$matrix-accents: ("+", ".join(TOKENS["matrixRotation"])+");"]
    for role,accent in TOKENS["roles"].items():
        ink=accent+"-ink" if accent+"-ink" in CSS else "ink-primary"
        contrast="d-fg" if role in ("neutral","compute") else "ink-deep"
        out.append(f"main#quarto-document-content .role-{role} {{ --section-accent: var(--{accent}); --section-ink: var(--{ink}); --item-accent: var(--{accent}); --item-ink: var(--{ink}); --table-accent: var(--{accent}); --table-ink: var(--{ink}); --figure-accent: var(--{accent}); --explicit-accent: var(--{accent}); --explicit-ink: var(--{ink}); --header-ink: var(--{contrast}); }}")
    out.append("// Compatibility mappings for unchanged existing QMD identifiers.")
    for kind,groups in TOKENS["legacyAccents"].items():
        for accent,ids in groups.items():
            selectors=", ".join("#"+i for i in ids)
            ink=f"d-{accent}-ink" if f"d-{accent}-ink" in CSS else "ink-primary"
            out.append(f"{selectors} {{ --{kind}-accent: var(--d-{accent}); --{kind}-ink: var(--{ink}); }}")
    return "\n".join(out)+"\n"


def outputs():
    result={HERE/"tokens.scss":scss()}
    fragments={}
    for path in sorted((HERE/"diagrams").glob("*.json")):
        spec=json.loads(path.read_text())
        result[DOCS/"figures"/(path.stem+".svg")]=diagram(spec)
        fragments[path.stem]=render_html(spec,path.stem,svg_root,scene_element)
    result[HERE/"diagram-fragments.json"]=json.dumps(fragments,ensure_ascii=False,indent=2)+"\n"
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="Verify all generated files without writing")
    args=parser.parse_args()
    stale=[]
    for path,content in outputs().items():
        if not path.exists() or path.read_text()!=content:
            if args.check:stale.append(str(path.relative_to(DOCS)))
            else:path.write_text(content)
    if stale:parser.exit(1,"Generated files out of date: "+", ".join(stale)+"\n")
    print(f"{len(outputs())-2} diagrams and theme tokens: "+("verified" if args.check else "generated"))


if __name__=="__main__":main()
