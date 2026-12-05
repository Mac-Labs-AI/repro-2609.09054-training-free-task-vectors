#!/usr/bin/env python3
"""Score saved generations with the paper's judge (gpt-4.1-mini-2025-04-14), using the UNMODIFIED
upstream `judge.OpenAiJudge` (logprob 0-100 aggregation, temperature 0, seed 0, top_logprobs 20).

    # cost/size estimate only, no network, no key needed:
    python judge_saved.py --dry-run GEN.csv [...]
    # real run (needs OPENAI_API_KEY in the environment; it is never printed or logged):
    python judge_saved.py --upstream ../upstream GEN.csv [...]

Each GEN.csv must have the sidecar GEN.csv.judge.json written by gen_only.py (exact prompt templates).
Resumable: every judgment is appended to GEN.csv.judgments.jsonl keyed by (row, metric); a rerun only
makes the missing calls. A manifest (attempted / succeeded / returned-None) is written to
GEN.csv.judge_manifest.json, and scored rows to GEN.scored.csv.
"""
import argparse, asyncio, json, os, sys, types
from pathlib import Path

PRICE_IN, PRICE_OUT = 0.40, 1.60  # USD per 1M tokens, gpt-4.1-mini list price (check before running)


def ntok(text):
    try:
        import tiktoken
        return len(tiktoken.get_encoding("o200k_base").encode(text))
    except Exception:
        return max(1, len(text) // 4)


def load(path):
    import pandas as pd
    df = pd.read_csv(path, keep_default_na=False)
    meta = json.load(open(str(path) + ".judge.json"))
    return df, meta


def estimate(paths):
    tot_calls = tot_in = 0
    for p in paths:
        df, meta = load(p)
        n_in = 0
        for m, jp in meta["judge_prompts"].items():
            for q, a in zip(df["question"], df["answer"]):
                n_in += ntok(jp["template"].format(question=q, answer=a)) + 8
        calls = len(df) * len(meta["judge_prompts"])
        tot_calls += calls; tot_in += n_in
        print(f"{p}: {calls} calls, ~{n_in:,} input tokens")
    cost = tot_in / 1e6 * PRICE_IN + tot_calls / 1e6 * PRICE_OUT
    print(f"TOTAL: {tot_calls} calls, ~{tot_in:,} input tokens, ~{tot_calls:,} output tokens -> ~${cost:.2f} at ${PRICE_IN}/${PRICE_OUT} per 1M")
    return tot_calls, tot_in, cost


async def score(path, upstream, max_conc):
    df, meta = load(path)
    cache_p = Path(str(path) + ".judgments.jsonl")
    done = {}
    if cache_p.exists():
        for l in open(cache_p):
            r = json.loads(l); done[(r["row"], r["metric"])] = r["score"]
    from judge import OpenAiJudge  # upstream, unmodified
    judges = {m: OpenAiJudge(meta["judge_model"], jp["template"], eval_type=jp["eval_type"]) for m, jp in meta["judge_prompts"].items()}
    sem = asyncio.Semaphore(max_conc)
    attempted = ok = none = err = 0
    fh = open(cache_p, "a")

    async def one(i, m, q, a):
        nonlocal attempted, ok, none, err
        async with sem:
            attempted += 1
            try:
                s = await judges[m].judge(question=q, answer=a)
            except Exception as e:  # keep going; error type only, never request content/headers
                err += 1
                return
            ok += 1; none += s is None
            fh.write(json.dumps({"row": i, "metric": m, "score": s}) + "\n"); fh.flush()
            done[(i, m)] = s

    tasks = [one(i, m, q, a) for m in judges for i, (q, a) in enumerate(zip(df["question"], df["answer"])) if (i, m) not in done]
    print(f"{path}: {len(tasks)} judge calls to make ({len(done)} cached)", flush=True)
    await asyncio.gather(*tasks)
    fh.close()
    for m in judges:
        df[m] = [done.get((i, m)) for i in range(len(df))]
    out = Path(str(path).removesuffix(".csv") + ".scored.csv")
    df.to_csv(out, index=False)
    man = {"judge_model": meta["judge_model"], "calls_attempted_this_run": attempted, "calls_succeeded_this_run": ok,
           "calls_errored_this_run": err, "judgments_returned_none_this_run": none,
           "rows": len(df), "complete": all((i, m) in done for m in judges for i in range(len(df)))}
    json.dump(man, open(str(path) + ".judge_manifest.json", "w"), indent=2)
    print(json.dumps(man))
    return df, meta


def summarize(df, trait):
    # upstream reporting: mean over all generations; table std = std of the 20 prompt-level means
    import pandas as pd
    t = pd.to_numeric(df[trait], errors="coerce"); c = pd.to_numeric(df["coherence"], errors="coerce")
    pm = t.groupby(df["question_id"]).mean()
    return {"trait_mean": float(t.mean()), "coherence_mean": float(c.mean()), "prompt_level_std": float(pm.std()),
            "n": int(t.notna().sum()), "n_prompts": int(pm.size)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--upstream", help="upstream repo root (for judge.py)")
    ap.add_argument("--max-concurrent", type=int, default=8)
    ap.add_argument("--summary-out")
    a = ap.parse_args()
    if a.dry_run:
        estimate(a.paths); return
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("OPENAI_API_KEY is not set; judging is pending (run with --dry-run for the estimate)")
    cfg = types.ModuleType("config"); cfg.setup_credentials = lambda: None; sys.modules["config"] = cfg
    sys.path.insert(0, str(Path(a.upstream).resolve()))
    summ = {}
    for p in a.paths:
        df, meta = asyncio.run(score(p, a.upstream, a.max_concurrent))
        summ[p] = summarize(df, meta["trait"]) | {"generation": meta["generation"]}
    if a.summary_out:
        json.dump(summ, open(a.summary_out, "w"), indent=2)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
