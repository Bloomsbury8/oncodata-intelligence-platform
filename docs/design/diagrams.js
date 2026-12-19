/* Only geometry is drawn here. All visible labels are ordinary HTML.
   Observe translations and resize: no dependency on a translation provider. */
(() => {
  "use strict";
  const ns = "http://www.w3.org/2000/svg";
  const pending = new Set();
  let request = 0;
  let printing = false;

  function route(flow) {
    const svg = flow.querySelector(".od-connectors");
    if (!svg) return;
    const rect = flow.getBoundingClientRect();
    const lines = svg.querySelector(".od-lines");
    const nodes = new Map([...flow.querySelectorAll("[data-node]")]
      .map(node => [node.dataset.node, node.getBoundingClientRect()]));
    const edges = JSON.parse(flow.dataset.edges);
    const identity = flow.dataset.identity === "true";
    const seen = new Set();
    const fragment = document.createDocumentFragment();
    const add = (ax, ay, bx, by, arrow = false) => {
      if (ax === bx && ay === by) return;
      const d = `M ${ax} ${ay} L ${bx} ${by}`;
      const key = d + arrow;
      if (seen.has(key)) return;
      seen.add(key);
      const path = document.createElementNS(ns, "path");
      path.setAttribute("d", d);
      if (identity) path.setAttribute("stroke-dasharray", "6 6");
      else if (arrow) path.setAttribute("marker-end", `url(#${flow.dataset.arrow})`);
      fragment.append(path);
    };
    for (const [source, target] of edges) {
      const a = nodes.get(source), b = nodes.get(target);
      if (!a || !b) continue;
      const ax = a.x+a.width/2-rect.x, ay = a.bottom-rect.y;
      const bx = b.x+b.width/2-rect.x, by = b.top-rect.y;
      if (Math.abs(ax-bx)<.5) add(ax,ay,bx,by,true);
      else {
        const mid=(ay+by)/2;
        add(ax,ay,ax,mid);add(ax,mid,bx,mid);add(bx,mid,bx,by,true);
      }
    }
    svg.setAttribute("viewBox", `0 0 ${rect.width} ${rect.height}`);
    lines.replaceChildren(fragment);
  }

  function fitMap(map) {
    // At normal sizes the available width determines the geometry. If a
    // localized label grows, enlarge the whole scene rather than shrink text.
    const host=map.parentElement;
    if (printing) {
      map.style.width="";
      return;
    }
    map.style.width="";
    let width=map.getBoundingClientRect().width;
    if (!width) return;
    const labels=[...map.querySelectorAll(".od-card, .od-map-label")];
    for(let i=0;i<9;i++){
      const factor=Math.max(1,...labels.map(el=>Math.max(
        el.scrollHeight/Math.max(el.clientHeight,1),
        el.scrollWidth/Math.max(el.clientWidth,1))));
      if (factor<=1.015) break;
      width=Math.ceil(width*Math.max(1.05,Math.min(factor*1.025,1.35)));
      map.style.width=width+"px";
    }
    // A very long translation should remain accessible even if its layout
    // exceeds the viewport: the wrapper scrolls locally.
  }

  function flush() {
    request=0;
    for(const d of pending){
      const flow=d.querySelector(".od-flow"), map=d.querySelector(".od-map");
      if(flow)route(flow);
      if(map)fitMap(map);
    }
    pending.clear();
  }
  function schedule(d){
    pending.add(d);
    if(!request)request=requestAnimationFrame(flush);
  }
  function start(){
    const diagrams=[...document.querySelectorAll(".od-diagram")];
    for(const d of diagrams){
      const flow=d.querySelector(".od-flow");
      if(flow){
        const ro=new ResizeObserver(()=>schedule(d));ro.observe(flow);
        for(const row of flow.querySelectorAll(".od-row"))ro.observe(row);
      }
      const map=d.querySelector(".od-map");
      if(map){
        // Observe the available width, not the canvas height we adjust.
        let width=d.clientWidth;
        new ResizeObserver(()=>{if(d.clientWidth!==width){width=d.clientWidth;schedule(d);}}).observe(d);
      }
      const observer=new MutationObserver(records=>{
        if(records.some(r=>!r.target.closest?.(".od-connectors") &&
                          !r.target.parentElement?.closest?.(".od-connectors")))schedule(d);
      });
      observer.observe(d,{childList:true,subtree:true,characterData:true});
      schedule(d);
    }
    document.fonts?.ready.then(()=>diagrams.forEach(schedule));
    window.addEventListener("beforeprint",()=>{
      printing=true;
      for(const d of diagrams){const m=d.querySelector(".od-map"); if(m)fitMap(m);const f=d.querySelector(".od-flow");if(f)route(f);}
    });
    window.addEventListener("afterprint",()=>{printing=false;diagrams.forEach(schedule);});
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);
  else start();
})();
