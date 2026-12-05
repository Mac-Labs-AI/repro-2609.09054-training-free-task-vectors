#!/usr/bin/env bash
# Reproduction of arXiv 2609.09054 (Training-Free Task Vectors), Llama-3.1-8B-Instruct.
# Usage: bash run.sh [setup|stage1|stage2|judge|judge-openai|aggregate|mmlu|all]   (all = every stage in order)
#   judge        : paper judge model gpt-4.1-mini via OpenRouter (needs OPENROUTER_API_KEY; ~$2.7 for 21 conditions)
#   judge-openai : same via OpenAI directly with logprob aggregation, exactly as upstream (needs OPENAI_API_KEY)
# Layout: <paper>/{space(this dir),upstream,.venv,work,logs}; model at <paper>/../models/Llama-3.1-8B-Instruct
# MODEL_REPO defaults to unsloth/Llama-3.1-8B-Instruct, whose safetensors are byte-identical to
# meta-llama/Llama-3.1-8B-Instruct (results/model_identity/). MODEL_REPO=meta-llama/Llama-3.1-8B-Instruct needs HF_TOKEN.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=${ROOT:-$HERE/..}; export ROOT
UPSTREAM_COMMIT=2584a31
setup() {
  [ -d "$ROOT/upstream" ] || git clone https://github.com/gabjp/training-free-task-vectors "$ROOT/upstream"
  git -C "$ROOT/upstream" checkout -q $UPSTREAM_COMMIT
  for p in "$HERE"/scripts/patches/*.patch; do git -C "$ROOT/upstream" apply --3way "$p" || true; done
  command -v uv >/dev/null || pip install -q uv
  [ -d "$ROOT/.venv" ] || uv venv -q --python 3.11 "$ROOT/.venv"
  . "$ROOT/.venv/bin/activate"; uv pip install -q -r "$HERE/env/requirements.lock.txt"
  M="$ROOT/../models/Llama-3.1-8B-Instruct"; [ -d "$M" ] || hf download "${MODEL_REPO:-unsloth/Llama-3.1-8B-Instruct}" --local-dir "$M" --exclude "original/*"
}
judge() { . "$ROOT/.venv/bin/activate"; uv pip install -q openai pandas
  python "$HERE/scripts/judge/judge_openrouter.py" "$ROOT"/work/gens/*.csv --upstream "$ROOT/upstream" --budget 5 \
    --summary-out "$ROOT/work/judge_summary.json" --ledger "$ROOT/work/judge_ledger.json"; }
judge_openai() { . "$ROOT/.venv/bin/activate"; python "$HERE/scripts/judge/judge_saved.py" --upstream "$ROOT/upstream" "$ROOT"/work/gens/*.csv; }
aggregate() { . "$ROOT/.venv/bin/activate"; python "$HERE/scripts/judge/aggregate_judged.py" "$ROOT/work/gens" --out "$HERE/results/judged_table1.json"
  python "$HERE/scripts/build_results.py" --space "$HERE"
  python -c "import json,sys;T=json.load(open(sys.argv[1]))['table1'];print('\n'.join(f\"{t} {T[t]['steering_selected']['coef']}\" for t in T if T[t].get('steering_selected') and T[t].get('steering_sweep_complete')))" "$HERE/results/judged_table1.json" > "$ROOT/work/steer_selected.txt"; }
case "${1:-all}" in
  setup) setup ;; stage1) bash "$HERE/scripts/p4_stage1.sh" ;; stage2) bash "$HERE/scripts/p4_stage2_gen.sh" ;;
  judge) judge ;; judge-openai) judge_openai ;; aggregate) aggregate ;;
  mmlu) ROOT=$ROOT bash "$HERE/scripts/p4_mmlu.sh"; mkdir -p "$HERE/results/mmlu"; cp "$ROOT"/work/mmlu/*.json "$HERE/results/mmlu/" ;;
  all) setup; bash "$HERE/scripts/p4_stage1.sh"; bash "$HERE/scripts/p4_stage2_gen.sh"; judge; aggregate; ROOT=$ROOT bash "$HERE/scripts/p4_mmlu.sh"; aggregate ;;
  *) echo "usage: $0 [setup|stage1|stage2|judge|judge-openai|aggregate|mmlu|all]"; exit 2 ;;
esac
