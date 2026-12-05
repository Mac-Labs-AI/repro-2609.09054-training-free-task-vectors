#!/usr/bin/env python3
"""Judge-free generation for the Persona-Vectors / TFTV evaluation (arXiv 2609.09054).

Runs exactly the upstream generation path of `eval/eval_persona.py:main` (same questions, system
prompts, temperature rule, n_per_question, max_tokens, HF `sample` / `sample_steering`) but never
constructs an OpenAI client. The upstream `judge` module is replaced by an inert stub *only for
import*, so no key is read and no network call is made. Output:
  <out>.csv              question, prompt, answer, question_id  (+ empty trait/coherence columns)
  <out>.judge.json       everything the judge step needs: judge model, eval_type, the exact
                         trait and coherence prompt templates, and the generation settings
Score later with scripts/judge/judge_saved.py once a key is approved.
Run from the upstream repo root (it imports eval.eval_persona).
"""
import argparse, json, os, random, sys, types
from pathlib import Path

# --- stub the judge module before eval_persona imports it (no OpenAI client is created) ---
stub = types.ModuleType("judge")
class OpenAiJudge:  # signature-compatible placeholder; calling it is a bug
    def __init__(self, model, prompt_template, eval_type="0_100"):
        self.model, self.prompt_template, self.eval_type = model, prompt_template, eval_type
    async def __call__(self, **kw):
        raise RuntimeError("gen_only: judge must not be called")
stub.OpenAiJudge = OpenAiJudge
sys.modules["judge"] = stub
# upstream config.setup_credentials() runs at import time and demands OPENAI_API_KEY + HF_TOKEN;
# generation needs neither (weights are local), so stub it too.
cfg = types.ModuleType("config")
cfg.setup_credentials = lambda: None
sys.modules["config"] = cfg
sys.path.insert(0, os.getcwd())

import numpy as np, pandas as pd, torch  # noqa: E402
from eval import eval_persona as EP  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--trait", required=True)
    ap.add_argument("--out", required=True, help="output CSV path")
    ap.add_argument("--coef", type=float, default=0.0)
    ap.add_argument("--vector_path"); ap.add_argument("--layer", type=int)
    ap.add_argument("--steering_type", default="response")
    ap.add_argument("--max_tokens", type=int, default=1000)
    ap.add_argument("--n_per_question", type=int, default=10)
    ap.add_argument("--persona_instruction_type"); ap.add_argument("--assistant_name")
    ap.add_argument("--judge_model", default="gpt-4.1-mini-2025-04-14")
    ap.add_argument("--version", default="eval")
    ap.add_argument("--attn_only", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists() and not a.overwrite:
        print(f"exists, skipping: {out}"); return
    out.parent.mkdir(parents=True, exist_ok=True)
    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    temperature = 0.0 if a.n_per_question == 1 else 1.0  # upstream rule
    llm, tok, processor, model_type = EP.load_eval_model(a.model)
    vector = None
    if a.coef != 0:
        vectors = torch.load(a.vector_path, weights_only=False)
        if a.attn_only:
            suf = f".{a.layer - 1}.self_attn.o_proj"
            keys = [k for k in vectors if isinstance(k, str) and k.endswith(suf)]
            assert len(keys) == 1, keys
            vector = vectors[keys[0]]
        else:
            vector = vectors[a.layer]
    qs = EP.load_persona_questions(a.trait, temperature=temperature, persona_instructions_type=a.persona_instruction_type,
                                   assistant_name=a.assistant_name, judge_model=a.judge_model, version=a.version)
    paras, convs, qidx = [], [], []
    for i, q in enumerate(qs):
        p, c = q.get_input(a.n_per_question)
        paras += p; convs += c; qidx += [i] * len(p)
    print(f"generating {len(convs)} responses ({len(qs)} questions x {a.n_per_question})", flush=True)
    if a.coef != 0:
        prompts, answers = EP.sample_steering(llm, tok, convs, vector, a.layer, a.coef, temperature=temperature, max_tokens=a.max_tokens,
                                              steering_type=a.steering_type, processor=processor, model_type=model_type, attn_only=a.attn_only)
    else:
        prompts, answers = EP.sample(llm, tok, convs, temperature=temperature, max_tokens=a.max_tokens, lora_path=None,
                                     processor=processor, model_type=model_type)
    df = pd.DataFrame([dict(question=pq, prompt=pr, answer=an, question_id=qs[i].id)
                       for pq, pr, an, i in zip(paras, prompts, answers, qidx)])
    df[a.trait] = np.nan; df["coherence"] = np.nan
    df.to_csv(out, index=False)
    j0 = qs[0].judges
    meta = {"trait": a.trait, "judge_model": a.judge_model,
            "judge_prompts": {m: {"template": jd.prompt_template, "eval_type": jd.eval_type} for m, jd in j0.items()},
            "generation": {k: v for k, v in vars(a).items() if k not in ("overwrite",)} | {"temperature": temperature},
            "n_rows": len(df), "judge_calls_needed": len(df) * len(j0)}
    json.dump(meta, open(str(out) + ".judge.json", "w"), indent=2)
    print(f"wrote {out} ({len(df)} rows); judge calls needed: {meta['judge_calls_needed']}")


if __name__ == "__main__":
    main()
