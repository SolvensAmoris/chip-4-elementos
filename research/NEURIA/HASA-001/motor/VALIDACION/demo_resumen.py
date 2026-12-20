from hasa_motor.engine import EngineConfig, run

r = run(EngineConfig())
print("run_hash:", r["results"]["run_hash"][:16],
      "| entradas ledger:", r["results"]["entries"],
      "| ledger:", r["results"]["ledger"]["verdict"])
for c in r["communities"]:
    h2 = [h["verdict"]["verdict"] for h in c["h2"]]
    dep = [d["verdict"]["verdict"] for d in c["dependence"]]
    tr = sorted({t["verdict"]["reason"] for t in c["transfer"]})
    winfl = [w["norm_influence_withdrawal"] for w in c["withdrawal"]]
    m2 = sorted({m["verdict"]["verdict"] for m in c["m2"]})
    print("  canal=%s | h2=%s dep=%s transfer=%s infl_retirada=%s m2=%s"
          % (c["channel"], h2, dep, tr, winfl, m2))
    for e in c["elaboration"]:
        m = e["measurement"]
        print("    %s retencion=%s distancia=%.3f campos_perdidos=%s"
              % (e["agent"], m["retention"], m["distance"], m["dropped_fields"]))