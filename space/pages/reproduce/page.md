# How to rerun

---
<!-- trackio-cell
{"type": "markdown", "id": "rerun", "created_at": "2026-12-02T10:30:00+00:00", "title": "How to rerun"}
-->
```bash
bash run.sh setup         # clone at 2584a31, apply patches, install the lock, download the model (MODEL_REPO to override)
bash run.sh stage1        # directions, Persona Vectors and the three TFTV edits
bash run.sh stage2        # 21 conditions x 200 responses, judge-free
bash run.sh judge         # GPT-4.1-mini via OpenRouter (OPENROUTER_API_KEY); resumable, budget-capped, writes a call manifest
bash run.sh judge-openai  # same judge via the OpenAI API with the exact logprob aggregation (OPENAI_API_KEY)
bash run.sh aggregate     # Table 1 from the raw judgments; writes the steering selection
bash run.sh mmlu          # zero-shot MMLU for base, TFTV edits and selected steering
bash run.sh all           # everything in order
```

`scripts/judge/judge_saved.py --dry-run` prints the call count and estimated cost without making any request. `scripts/p4_fix_pv_steer.sh` is the recovery path used on December 1, and `SKIP_EXISTING=1` makes stage 2 skip conditions that already have output.
