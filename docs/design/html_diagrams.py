"""Accessible HTML diagram renderer. Text stays in the document DOM.

The diagram JSON is still the single source for the SVG and HTML renderers.
Only complex scenes retain vector geometry (with all visible text removed).
"""
import html
import json
from xml.etree import ElementTree as ET
from technical_type import runs


def esc(value):
    return html.escape(str(value), quote=True)


def technical(value):
    return "".join(f'<span class="od-technical">{esc(t)}</span>' if mono else esc(t)
                   for t, mono in runs(str(value)))


def markers(prefix):
    return (f'<svg class="od-connectors" aria-hidden="true" focusable="false">'
            f'<defs><marker id="{prefix}-arrow" viewBox="0 0 10 10" refX="8.5" refY="5" '
            'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
            '<path d="M 0 1.3 L 9 5 L 0 8.7 z" fill="currentColor"/></marker></defs>'
            '<g class="od-lines"></g></svg>')


def card(node, ident, style=""):
    role=esc(node["role"])
    # No color here: roles are resolved by the shared theme.
    attrs=f'class="od-card role-{role}" data-node="{esc(ident)}"'
    if style: attrs+=f' style="{esc(style)}"'
    if node.get("align")=="left":attrs=attrs.replace('od-card ', 'od-card od-left ')
    title=f'<div class="od-card-title">{technical(node["title"])}</div>'
    body=node.get("body", "")
    paragraphs=body if isinstance(body,list) else [body]
    content=''.join(f'<div class="od-card-line">{technical(t)}</div>' for t in paragraphs if t)
    if node.get("meta"):content+=f'<div class="od-card-meta">{esc(node["meta"])}</div>'
    if node.get("step"):
        attrs=attrs.replace('od-card ', 'od-card od-step ')
        return f'<div {attrs}><div class="od-step-number">{esc(node["step"])}</div><div class="od-step-content">{title}<div class="od-card-body">{content}</div></div></div>'
    return f'<div {attrs}>{title}<div class="od-card-body">{content}</div></div>'


def html_flow(spec, stem):
    nodes=spec["nodes"];rows=spec["rows"];edges=spec["edges"]
    if {n for row in rows for n in row}!=set(nodes):
        raise ValueError(f"{stem}: invalid HTML row membership")
    position={n:i for i,row in enumerate(rows) for n in row}
    for a,b in edges:
        if a not in position or b not in position or position[b]!=position[a]+1:
            raise ValueError(f"{stem}: invalid HTML edge {a} -> {b}")
    data=esc(json.dumps(edges,separators=(",",":")))
    identity=spec.get("edgeStyle")=="identity"
    out=[f'<div class="od-diagram" role="group" translate="yes" data-diagram="{esc(stem)}" tabindex="0">',
         f'<div class="od-flow" data-edges="{data}" data-arrow="{esc(stem)}-arrow" data-identity="{str(identity).lower()}" data-max-cols="{max(map(len,rows))}">']
    if spec.get("title"):out.append(f'<div class="od-diagram-title">{technical(spec["title"])}</div>')
    if edges:out.append(markers(stem))
    for row in rows:
        mode="od-connected" if edges else "od-unconnected"
        out.append(f'<div class="od-row {mode}" style="--od-cols:{len(row)}">')
        for n in row:out.append(card(nodes[n],n))
        out.append('</div>')
    if spec.get("footer"):out.append(f'<div class="od-diagram-footer">{technical(spec["footer"])}</div>')
    out.append('</div></div>')
    return '\n'.join(out)


def scene_parts(spec):
    """Extract logical cards from the source scene, without transcribing labels."""
    frames={};loose=[];active=None
    for obj in spec["elements"]:
        if obj.get("component")=="frame":
            active=obj["id"];frames[active]={"frame":obj,"labels":[]}
        elif obj.get("tag")=="text":
            a=obj["attrs"];x,y=float(a["x"]),float(a["y"])
            if active:
                bx,by,bw,bh=frames[active]["frame"]["box"]
                if bx<=x<=bx+bw and by<=y<=by+bh:
                    frames[active]["labels"].append(obj);continue
            loose.append(obj);active=None
        elif obj.get("tag") not in {"line"}:
            active=None
    return frames,loose


def node_from_frame(entry):
    frame=entry["frame"];labels=entry["labels"]
    step=frame["variant"]=="step"
    n={"role":frame["accent"],"title":labels[int(step)]["text"]}
    if step:n["step"]=labels[0]["text"]
    if labels[int(step)]["attrs"].get("text-anchor")!="middle":n["align"]="left"
    body=labels[1+int(step):];meta=[];lines=[]
    for obj in body:
        if obj["attrs"].get("font-family")=="@mono":meta.append(obj["text"])
        else:lines.append(obj["text"])
    if meta:n["meta"]=" ".join(meta)
    # Distinguish deliberate lists from wrapped sentences via their baseline gap.
    if len(body)>1 and not meta and all(float(b["attrs"]["y"])-float(a["attrs"]["y"])>=27 for a,b in zip(body,body[1:])):
        n["body"]=lines
    else:n["body"]=" ".join(lines)
    return n


def box_style(box,w,h):
    x,y,bw,bh=box
    return f'left:{x/w*100:.5f}%;top:{y/h*100:.5f}%;width:{bw/w*100:.5f}%;height:{bh/h*100:.5f}%'


def html_map(spec,stem,frames,loose,svg_root,scene_element):
    _,_,w,h=map(float,spec["viewBox"].split())
    # Remove frames and text: all card and label text is real HTML, never SVG.
    root=svg_root(w,h)
    root.attrib.update({"class":"od-map-art","aria-hidden":"true","focusable":"false","preserveAspectRatio":"none"})
    root.attrib.pop("role",None)
    for obj in spec["elements"]:
        if obj.get("component")!="frame" and obj.get("tag")!="text":
            scene_element(root,obj)
    # Prefix decorative ids to avoid accidental collisions with other diagrams.
    for el in root.iter():
        if "id" in el.attrib:el.set("id",stem+"-"+el.get("id"))
        for k,v in list(el.attrib.items()):
            if v.startswith("url(#"):el.set(k,"url(#"+stem+"-"+v[5:])
    out=[f'<div class="od-diagram" role="group" translate="yes" data-diagram="{esc(stem)}" tabindex="0">',
         f'<div class="od-map" style="--od-aspect:{w:g}/{h:g}">',ET.tostring(root,encoding="unicode")]
    for ident,entry in frames.items():
        out.append(card(node_from_frame(entry),ident,box_style(entry["frame"]["box"],w,h)))
    used=[]
    for slot in spec["htmlLayout"]["labelSlots"]:
        indices=slot["labels"];used+=indices;ls=[loose[i] for i in indices]
        style=box_style(slot["box"],w,h)
        attrs=ls[0]["attrs"];color=attrs.get("fill","$ink-primary")[1:]
        weight=attrs.get("font-weight","400");align="left" if attrs.get("text-anchor")!="middle" else "center"
        role="od-map-heading" if float(weight)>=700 else ""
        if attrs.get("font-family")=="@mono":role+=" od-map-mono"
        style+=f';color:var(--{color});font-weight:{weight};text-align:{align}'
        # Labels that are a sentence split over several SVG lines are reunited.
        if slot.get("lineBreaks"):
            content='<br>'.join(technical(e["text"]) if "@mono" != attrs.get("font-family") else esc(e["text"]) for e in ls)
        else:
            label=" ".join(e["text"] for e in ls)
            content=esc(label) if attrs.get("font-family")=="@mono" else technical(label)
        out.append(f'<div class="od-map-label {role}" style="{esc(style)}"><span>{content}</span></div>')
    if sorted(used)!=list(range(len(loose))):raise ValueError(f"{stem}: incomplete label slot coverage {used}")
    out.append('</div></div>')
    return '\n'.join(out)


def render_html(spec,stem,svg_root,scene_element):
    if spec["type"]=="flow":return html_flow(spec,stem)
    frames,loose=scene_parts(spec)
    layout=spec.get("htmlLayout",{})
    if layout.get("mode")=="flow":
        if loose:raise ValueError(f"{stem}: loose labels not included in flow")
        nodes={ident:node_from_frame(entry) for ident,entry in frames.items()}
        return html_flow({"nodes":nodes,**layout},stem)
    if layout.get("mode")=="map":
        return html_map(spec,stem,frames,loose,svg_root,scene_element)
    raise ValueError(f"{stem}: scene requires an explicit HTML layout")
