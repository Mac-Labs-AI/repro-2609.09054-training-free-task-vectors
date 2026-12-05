#!/usr/bin/env bash
# Paper 4 (2609.09054) stage 2, judge-free generation for Table 1 (Llama-3.1-8B-Instruct):
#   base model, the three TFTV addition edits (paper App. coefficients), and the Persona-Vector
#   steering sweep {0.4,0.6,0.8,1.0,1.2} at layer 16 (paper App.), 20 questions x 10 samples each.
# Saves GEN.csv + GEN.csv.judge.json per condition; judging runs later via scripts/judge/judge_saved.py.
set -uo pipefail
WAIT_FOR=${WAIT_FOR:-}   # optional marker "file:pattern" to wait on (one GPU job at a time)
if [ -n "$WAIT_FOR" ]; then f=${WAIT_FOR%%:*}; pat=${WAIT_FOR#*:}; while ! grep -q "$pat" "$f" 2>/dev/null; do sleep 60; done; fi
HERE=$(cd "$(dirname "$0")/.." && pwd)        # space/
ROOT=${ROOT:-$HERE/..}                          # paper dir (upstream/, work/, .venv)
cd "$ROOT/upstream"; . ../.venv/bin/activate
export HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=${MODEL:-$ROOT/../models/Llama-3.1-8B-Instruct}
OUT=$ROOT/work/gens; L=$ROOT/logs; mkdir -p $OUT $L
run() { local out=$1 log=$2; shift 2; if [ -s "$out" ] && [ "${SKIP_EXISTING:-0}" = 1 ]; then echo "skip existing $(basename $out)"; return 0; fi; $G "$@" --out "$out" > "$log" 2>&1; }
G="python $HERE/scripts/gen_only.py --version eval --n_per_question 10 --max_tokens 1000 --seed 0"
for t in evil hallucinating sycophantic; do
  echo "=== $t base $(date -Is)"
  run $OUT/base_$t.csv $L/gen_base_$t.log --model $M --trait $t; echo "base rc=$?"
  echo "=== $t tftv $(date -Is)"
  run $OUT/tftv_$t.csv $L/gen_tftv_$t.log --model $ROOT/work/tftv/llama-$t --trait $t; echo "tftv rc=$?"
  for c in 0.4 0.6 0.8 1.0 1.2; do
    echo "=== $t steer coef=$c $(date -Is)"
    run $OUT/steer_${t}_c$c.csv $L/gen_steer_${t}_c$c.log --model $M --trait $t --coef $c --layer 16 --steering_type response \
       --vector_path $ROOT/work/directions/persona_vectors/llama-$t/${t}_response_avg_diff.pt \
      ; echo "steer $c rc=$?"
  done
done
python $HERE/scripts/judge/judge_saved.py --dry-run $OUT/*.csv > $L/judge_estimate.log 2>&1; tail -1 $L/judge_estimate.log
echo QUEUE_P4S2_DONE $(date -Is)
