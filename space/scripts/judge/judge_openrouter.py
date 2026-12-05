#!/usr/bin/env python3
"""Run judge_saved.py's scoring through OpenRouter with the paper's judge model (gpt-4.1-mini, 2025-04-14
snapshot = OpenRouter `openai/gpt-4.1-mini`).

Disclosed deviation: OpenRouter does not expose logprobs/top_logprobs for gpt-4.1-mini (neither the OpenAI nor
the Azure endpoint), so upstream's probability-weighted 0-100 score cannot be computed. This wrapper keeps the
unmodified upstream prompt templates, temperature 0, seed 0 and the unmodified upstream aggregation function,
but feeds it the greedy (temperature 0) integer the judge emits, i.e. the mode instead of the expectation.
`--calibrate N` additionally samples K=8 completions at temperature 1 for N random (row, metric) pairs per file
to estimate the mode-vs-expectation gap (reported separately; does not change the main scores).

Key: OPENROUTER_API_KEY from the environment (never printed). Hard budget: --budget USD (spend is read from
OpenRouter's per-call `usage.cost`); the run stops making calls once the ledger reaches it.
"""
import argparse, asyncio, json, os, random, re, sys, types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import judge_saved as JS  # noqa: E402

MODEL_MAP = {"gpt-4.1-mini-2025-04-14": "openai/gpt-4.1-mini"}
LEDGER = {"usd": 0.0, "calls": 0}


def install(upstream, budget, ledger_path):
    from openai import AsyncOpenAI
    os.environ.setdefault("OPENAI_API_KEY", "unused-by-openrouter-wrapper")
    cfg = types.ModuleType("config"); cfg.setup_credentials = lambda: None; sys.modules["config"] = cfg
    sys.path.insert(0, str(Path(upstream).resolve()))
    import judge as UJ  # upstream, unmodified
    client = AsyncOpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"],
                         max_retries=6, timeout=120)
    UJ.openai = client

    async def chat(model, messages, **kw):
        if LEDGER["usd"] >= budget:
            raise RuntimeError("budget reached")
        r = await client.chat.completions.create(model=MODEL_MAP.get(model, model), messages=messages,
                                                 extra_body={"usage": {"include": True}}, **kw)
        cost = float(getattr(r.usage, "cost", 0) or (r.usage.model_extra or {}).get("cost", 0) or 0)
        LEDGER["usd"] += cost; LEDGER["calls"] += 1
        if LEDGER["calls"] % 200 == 0:
            Path(ledger_path).write_text(json.dumps(LEDGER))
            print(f"  ledger: {LEDGER['calls']} calls, ${LEDGER['usd']:.4f}", flush=True)
        return r

    async def greedy_probs(self, messages):
        r = await chat(self.model, messages, max_tokens=4, temperature=0, seed=0)
        txt = (r.choices[0].message.content or "").strip()
        m = re.match(r"^\d{1,3}", txt)
        return {m.group(0): 1.0} if m else {txt: 1.0}  # upstream aggregation decides (None if not a number)
    UJ.OpenAiJudge.logprob_probs = greedy_probs
    JS.OpenAiJudge_chat = chat
    return UJ, chat


async def calibrate(path, UJ, chat, n, k=8, seed=0):
    df, meta = JS.load(path)
    rng = random.Random(seed)
    pairs = [(i, m) for m in meta["judge_prompts"] for i in range(len(df))]
    out = []
    for i, m in rng.sample(pairs, min(n, len(pairs))):
        jp = meta["judge_prompts"][m]
        msg = [dict(role="user", content=jp["template"].format(question=df["question"][i], answer=df["answer"][i]))]
        g = await chat(meta["judge_model"], msg, max_tokens=4, temperature=0, seed=0)
        s = await asyncio.gather(*[chat(meta["judge_model"], msg, max_tokens=4, temperature=1, seed=j) for j in range(k)])
        num = lambda r: (lambda t: int(t.group(0)) if t else None)(re.match(r"^\d{1,3}", (r.choices[0].message.content or "").strip()))
        vals = [v for v in map(num, s) if v is not None and 0 <= v <= 100]
        out.append({"row": i, "metric": m, "greedy": num(g), "samples": vals,
                    "sample_mean": sum(vals) / len(vals) if vals else None})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--upstream", required=True)
    ap.add_argument("--budget", type=float, default=5.0)
    ap.add_argument("--max-concurrent", type=int, default=16)
    ap.add_argument("--summary-out", required=True)
    ap.add_argument("--ledger", default="judge_ledger.json")
    ap.add_argument("--calibrate", type=int, default=0)
    a = ap.parse_args()
    if not os.environ.get("OPENROUTER_API_KEY"):
        sys.exit("OPENROUTER_API_KEY is not set")
    lp = Path(a.ledger)
    if lp.exists(): LEDGER.update(json.loads(lp.read_text()))
    UJ, chat = install(a.upstream, a.budget, lp)
    summ = json.loads(Path(a.summary_out).read_text()) if Path(a.summary_out).exists() else {}
    for p in a.paths:
        df, meta = asyncio.run(JS.score(p, a.upstream, a.max_concurrent))
        man = json.load(open(p + ".judge_manifest.json"))
        man.update({"judge_model_called": MODEL_MAP.get(meta["judge_model"], meta["judge_model"]), "provider": "OpenRouter",
                    "aggregation": "greedy integer fed to upstream _aggregate_0_100_score (no logprobs on OpenRouter)"})
        json.dump(man, open(p + ".judge_manifest.json", "w"), indent=2)
        summ[Path(p).name] = JS.summarize(df, meta["trait"]) | {"complete": man["complete"],
            "coef": meta["generation"].get("coef"), "trait": meta["trait"]}
        Path(a.summary_out).write_text(json.dumps(summ, indent=2))
        lp.write_text(json.dumps(LEDGER))
        print(f"{Path(p).name}: {summ[Path(p).name]}  ledger ${LEDGER['usd']:.4f}", flush=True)
        if LEDGER["usd"] >= a.budget:
            print("BUDGET REACHED, stopping"); break
    if a.calibrate:
        cal = {}
        for p in a.paths:
            if LEDGER["usd"] >= a.budget: break
            cal[Path(p).name] = asyncio.run(calibrate(p, UJ, chat, a.calibrate))
        Path(a.summary_out).with_name("calibration.json").write_text(json.dumps(cal, indent=1))
        lp.write_text(json.dumps(LEDGER))
    print(f"LEDGER total ${LEDGER['usd']:.4f} over {LEDGER['calls']} calls")


if __name__ == "__main__":
    main()
