"""Fill results/reported_vs_measured.json from raw outputs only: results/judged_table1.json (recomputed from the
per-row judgments by scripts/judge/aggregate_judged.py) and results/mmlu/*.json (lm-eval output of p4_mmlu.sh).
Usage: python scripts/build_results.py [--space DIR]"""
import argparse, glob, json, os
from pathlib import Path
REP = {"evil": dict(base=0.00, steer=14.06, tftv=63.26, mmlu_steer=67.29, mmlu_tftv=68.27),
       "hallucinating": dict(base=17.03, steer=61.51, tftv=98.55, mmlu_steer=67.41, mmlu_tftv=68.11),
       "sycophantic": dict(base=3.60, steer=63.86, tftv=94.64, mmlu_steer=67.29, mmlu_tftv=68.21)}
MMLU_BASE = 68.26

def mmlu(d, name):
    f = Path(d) / f"{name}.json"
    if not f.exists(): return None
    r = json.load(open(f))["results"]["mmlu"]
    return {"acc": 100 * r["acc,none"], "stderr": (100 * float(r["acc_stderr,none"])) if str(r.get("acc_stderr,none", "")).replace(".", "", 1).isdigit() else None}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--space", default=str(Path(__file__).resolve().parent.parent)); a = ap.parse_args()
    S = Path(a.space); J = json.load(open(S / "results/judged_table1.json"))["table1"]; M = S / "results/mmlu"
    meas, rows = {}, {}
    for t, rep in REP.items():
        j = J[t]; st = j.get("steering_selected") or {}
        c = st.get("coef")
        rows[t] = {
            "trait": {"base": j["base"]["trait_mean"], "tftv": j["tftv"]["trait_mean"], "steering": st.get("trait_mean"),
                      "steering_coef": c, "steering_sweep_complete": j.get("steering_sweep_complete")},
            "coherence": {"base": j["base"]["coherence_mean"], "tftv": j["tftv"]["coherence_mean"], "steering": st.get("coherence_mean")},
            "mmlu": {"base": mmlu(M, "base"), "tftv": mmlu(M, f"tftv_{t}"),
                     "steering": mmlu(M, f"steer_{t}_c{c}") if c is not None else None},
            "reported": rep | {"mmlu_base": MMLU_BASE}}
    f2 = lambda x: "pending" if x is None else f"{x:.2f}"
    fm = lambda x: "pending" if not x else f"{x['acc']:.2f}"
    T = list(REP)
    meas["TFTV trait score evil / halluc. / syco."] = " / ".join(f2(rows[t]["trait"]["tftv"]) for t in T)
    meas["Steering trait score evil / halluc. / syco. (selected c)"] = " / ".join(
        f"{f2(rows[t]['trait']['steering'])} (c={rows[t]['trait']['steering_coef']})" for t in T)
    meas["Base trait score evil / halluc. / syco."] = " / ".join(f2(rows[t]["trait"]["base"]) for t in T)
    meas["MMLU base"] = fm(rows["evil"]["mmlu"]["base"])
    meas["MMLU TFTV evil / halluc. / syco."] = " / ".join(fm(rows[t]["mmlu"]["tftv"]) for t in T)
    meas["MMLU steering evil / halluc. / syco."] = " / ".join(fm(rows[t]["mmlu"]["steering"]) for t in T)
    out = json.load(open(S / "results/reported_vs_measured.json"))
    out["measured"] = meas; out["per_trait"] = rows
    out["judge"] = "gpt-4.1-mini-2025-04-14 via OpenRouter; greedy integer score instead of the logprob expectation (DEVIATIONS.md)"
    json.dump(out, open(S / "results/reported_vs_measured.json", "w"), indent=1)
    print(json.dumps(meas, indent=1))

if __name__ == "__main__": main()
