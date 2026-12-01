#!/usr/bin/env python3
"""SMVFD EXP-002: triangulación dinámica de tres movimientos. Simulación sintética."""
from __future__ import annotations
import csv, json, math, random
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "exp002"
N, DT, WINDOW, STEP, SEED, PERSISTENCE = 6000, 1.0, 1000, 200, 42002, 3

def smoothstep(x, a, b):
    z=max(0.0,min(1.0,(x-a)/(b-a))); return z*z*(3-2*z)

def integrate(freqs):
    out=[]; phase=0.0
    for f in freqs:
        phase += 2*math.pi*f*DT; out.append(phase)
    return out

def unwrap(values):
    out=[values[0]]; offset=0.0; previous=values[0]
    for value in values[1:]:
        delta=value-previous
        if delta>math.pi: offset-=2*math.pi
        elif delta < -math.pi: offset+=2*math.pi
        out.append(value+offset); previous=value
    return out

def make_case(name):
    rng=random.Random(SEED+{"bridge":1,"perturber":2,"mediator":3}[name])
    t=[i*DT for i in range(N)]
    if name=="bridge":
        fc=[.020+.0005*math.sin(2*math.pi*x/1800) for x in t]
        pc=integrate(fc); pa=[]; pb=[]; wa=wb=0.0
        for v in pc:
            wa+=rng.gauss(0,.012); wb+=rng.gauss(0,.015)
            pa.append(.5*v+wa); pb.append(2.5*v+wb)
        phases={"A":pa,"B":pb,"C":pc}
    elif name=="perturber":
        phases={"A":integrate([.010]*N),"B":integrate([.050]*N),
                "C":integrate([.020+.006*smoothstep(x,1600,3600) for x in t])}
        for key,sigma in (("A",.00025),("B",.00035),("C",.0012)):
            drift=0.0
            for i in range(N):
                drift+=rng.gauss(0,sigma); phases[key][i]+=drift
    elif name=="mediator":
        phases={"A":integrate([.010]*N),
                "B":integrate([.050-.010*smoothstep(x,2700,3400) for x in t]),
                "C":integrate([.020+.005*smoothstep(x,1400,2000) for x in t])}
        for key,sigma in (("A",.00015),("B",.00020),("C",.00025)):
            drift=0.0
            for i in range(N):
                drift+=rng.gauss(0,sigma); phases[key][i]+=drift
    else: raise ValueError(name)
    observed={}
    for key,phase in phases.items():
        vals=[math.atan2(math.sin(v)+rng.gauss(0,.025),math.cos(v)+rng.gauss(0,.025)) for v in phase]
        observed[key]=unwrap(vals)
    return t,observed

def slope(x,y):
    mx=sum(x)/len(x); my=sum(y)/len(y)
    den=sum((v-mx)**2 for v in x)
    return None if den<=1e-15 else sum((a-mx)*(b-my) for a,b in zip(x,y))/den

def pair_stats(a,b):
    ratio=slope(a,b)
    if ratio is None or ratio<=0: return None
    frac=Fraction(ratio).limit_denominator(12); p,q=frac.numerator,frac.denominator
    residual=[q*y-p*x for x,y in zip(a,b)]
    plv=math.hypot(sum(math.cos(v) for v in residual),sum(math.sin(v) for v in residual))/len(residual)
    return {"ratio":ratio,"fraction":f"{p}/{q}","plv":plv}

def median(values):
    v=sorted(values); n=len(v)
    return v[n//2] if n%2 else (v[n//2-1]+v[n//2])/2

def analyze_case(name):
    t,ph=make_case(name); rows=[]
    for start in range(0,N-WINDOW+1,STEP):
        end=start+WINDOW
        a,b,c=(ph[k][start:end] for k in ("A","B","C"))
        ab,bc,ac=pair_stats(a,b),pair_stats(b,c),pair_stats(a,c)
        if not all((ab,bc,ac)): continue
        E=abs(ab["ratio"]*bc["ratio"]-ac["ratio"])/max(abs(ac["ratio"]),1e-12)
        R=(ab["plv"]+bc["plv"]+ac["plv"])/3
        rows.append({"time":t[start+WINDOW//2],"AB":ab,"BC":bc,"AC":ac,"E":E,"R":R})
    baseE=median([r["E"] for r in rows[:3]])
    mad=median([abs(r["E"]-baseE) for r in rows[:3]])
    threshold=max(6*1.4826*mad,.0005)
    baseAC=median([r["AC"]["ratio"] for r in rows[:3]])
    baseBC=median([r["BC"]["ratio"] for r in rows[:3]])
    consecutive=0; trigger=None; reason=None
    for r in rows[3:]:
        closure=r["E"]>baseE+threshold
        c_edges=abs(r["AC"]["ratio"]-baseAC)>.05 and abs(r["BC"]["ratio"]-baseBC)>.05
        consecutive=consecutive+1 if (closure or c_edges) else 0
        if consecutive>=PERSISTENCE:
            trigger=r["time"]; reason="closure_E" if closure else "dual_edge_C"; break
    first,last=rows[0],rows[-1]
    changes={edge:{"ratio_delta":last[edge]["ratio"]-first[edge]["ratio"],
                   "plv_initial":first[edge]["plv"],"plv_final":last[edge]["plv"]}
             for edge in ("AB","BC","AC")}
    lead=ct=abt=None; ablation=None
    if name=="mediator":
        c0,b0=first["AC"]["ratio"],first["AB"]["ratio"]
        ct=next((r["time"] for r in rows if abs(r["AC"]["ratio"]-c0)>.12),None)
        abt=next((r["time"] for r in rows if abs(r["AB"]["ratio"]-b0)>.12),None)
        if ct is not None and abt is not None: lead=abt-ct
    if name=="bridge":
        rr=random.Random(SEED+991); ci=integrate([.020]*N); wander=0.0
        for i in range(N):
            wander+=rr.gauss(0,.010); ci[i]+=wander
        ablation={"AC_plv_with_C":first["AC"]["plv"],"BC_plv_with_C":first["BC"]["plv"],
                  "AC_plv_without_C":pair_stats(ph["A"][:WINDOW],ci[:WINDOW])["plv"],
                  "BC_plv_without_C":pair_stats(ph["B"][:WINDOW],ci[:WINDOW])["plv"]}
    return {"scenario":name,"rows":rows,"baseline_E":baseE,"threshold_E":threshold,
            "max_E":max(r["E"] for r in rows),"final_R":last["R"],
            "mensis_time":trigger,"mensis_reason":reason,"pair_changes":changes,
            "C_lead_time":lead,"C_transition_time":ct,"AB_transition_time":abt,
            "bridge_ablation":ablation}

def render_html(results,path):
    colors={"AB":"#2563eb","BC":"#d97706","AC":"#059669"}
    panels=[]; w,h=900,250
    for title,field in (("Relaciones entre movimientos","ratio"),("Error de cierre E","E"),("Sincronización global R","R")):
        vals=[row[e][field] for r in results for row in r["rows"] for e in ("AB","BC","AC")] if field=="ratio" else [row[field] for r in results for row in r["rows"]]
        lo,hi=min(vals),max(vals)
        if hi-lo<1e-9: hi=lo+1
        lines=[]
        for ri,r in enumerate(results):
            edges=("AB","BC","AC") if field=="ratio" else (field,)
            for edge in edges:
                pts=[]
                for i,row in enumerate(r["rows"]):
                    v=row[edge][field] if field=="ratio" else row[field]
                    x=55+(w-90)*i/max(1,len(r["rows"])-1); y=h-35-(h-65)*(v-lo)/(hi-lo)
                    pts.append(f"{x:.1f},{y:.1f}")
                color=colors[edge] if field=="ratio" else ("#7c3aed" if field=="E" else ["#2563eb","#d97706","#059669"][ri])
                lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="{" ".join(pts)}"/>')
        panels.append(f'<section><h2>{title}</h2><svg viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><line x1="55" y1="20" x2="55" y2="{h-35}" stroke="#94a3b8"/><line x1="55" y1="{h-35}" x2="{w-30}" y2="{h-35}" stroke="#94a3b8"/><text x="8" y="20" fill="#64748b">{hi:.3g}</text><text x="8" y="{h-35}" fill="#64748b">{lo:.3g}</text>{"".join(lines)}</svg></section>')
    cards=[]
    for r in results:
        ab=r["bridge_ablation"]
        extra=(f'<p>Ablación C: AC {ab["AC_plv_with_C"]:.3f} → {ab["AC_plv_without_C"]:.3f}; BC {ab["BC_plv_with_C"]:.3f} → {ab["BC_plv_without_C"]:.3f}</p>') if ab else ""
        cards.append(f'<article><h2>{r["scenario"].title()}</h2><p>Mensis: {r["mensis_time"]} · disparador: {r["mensis_reason"] or "ninguno"}</p><p>E base {r["baseline_E"]:.5f} · E máximo {r["max_E"]:.5f} · R final {r["final_R"]:.3f}</p><p>Anticipación observada de C: {r["C_lead_time"]}</p>{extra}</article>')
    path.write_text(f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SMVFD EXP-002</title><style>body{{font:16px system-ui;background:#f8fafc;color:#0f172a;margin:0}}main{{max-width:1000px;margin:auto;padding:28px}}section,article{{background:white;border:1px solid #e2e8f0;border-radius:12px;padding:16px;margin:16px 0}}svg{{width:100%;height:auto}}.note{{background:#fff7ed;padding:12px;border-left:4px solid #d97706}}</style><main><h1>SMVFD · EXP-002</h1><p>Triangulación dinámica: puente, perturbador y mediador.</p><p class="note"><b>Alcance:</b> simulación sintética reproducible. No demuestra causalidad ni representa observaciones astronómicas.</p>{"".join(cards)}{"".join(panels)}<p>R = promedio de PLV por pareja. E = cierre relativo de tres estimaciones independientes. Mensis requiere tres ventanas consecutivas. El diagnóstico de C es candidato, no atribución causal.</p></main></html>''',encoding="utf-8")

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    results=[analyze_case(x) for x in ("bridge","perturber","mediator")]
    (OUT/"results.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
    with (OUT/"metrics.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["scenario","time","r_AB","r_BC","r_AC","E","R","PLV_AB","PLV_BC","PLV_AC"])
        for r in results:
            for x in r["rows"]: w.writerow([r["scenario"],x["time"],x["AB"]["ratio"],x["BC"]["ratio"],x["AC"]["ratio"],x["E"],x["R"],x["AB"]["plv"],x["BC"]["plv"],x["AC"]["plv"]])
    render_html(results,OUT/"index.html")
    for r in results: print(r["scenario"],"Mensis",r["mensis_time"],r["mensis_reason"],"C lead",r["C_lead_time"],"Emax",round(r["max_E"],6))
    print("Artifacts:",OUT)

if __name__=="__main__": main()
