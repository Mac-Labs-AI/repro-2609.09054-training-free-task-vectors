#!/usr/bin/env bash
# TFTV Table 1 utility half: zero-shot MMLU with the authors' eval_utility.py (lm-eval) for the base model, the three
# TFTV edits, and the steering coefficient selected by the judge (highest trait with coherence >= 70) per trait.
# STEER_FILE holds lines "trait coef" written after judging; steering runs wait for it (up to WAIT_H hours).
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=${ROOT:-$HERE/../..}; cd "$ROOT/upstream"; . "$ROOT/.venv/bin/activate"
M=${M:-$ROOT/../models/Llama-3.1-8B-Instruct}; O=$ROOT/work/mmlu; L=$ROOT/logs; mkdir -p $O $L
STEER_FILE=${STEER_FILE:-$ROOT/work/steer_selected.txt}; WAIT_H=${WAIT_H:-8}; BS=${BS:-8}
run() { # name model [extra args]
  local n=$1 m=$2; shift 2; [ -f $O/$n.json ] && { echo "skip $n"; return; }
  echo "=== mmlu $n $(date -Is)"
  python eval_utility.py --model "$m" --task mmlu --device cuda:0 --batch_size $BS --output_file $O/$n.json "$@" > $L/mmlu_$n.log 2>&1
  echo "mmlu $n rc=$? $(date -Is)"
}
run base "$M"
for t in evil hallucinating sycophantic; do run tftv_$t "$ROOT/work/tftv/llama-$t"; done
t0=$(date +%s); while [ ! -f "$STEER_FILE" ] && [ $(( $(date +%s) - t0 )) -lt $((WAIT_H*3600)) ]; do sleep 120; done
[ -f "$STEER_FILE" ] || { echo "no steering selection after ${WAIT_H} h; steering MMLU not run"; exit 0; }
while read -r t c; do [ -n "$t" ] || continue
  run steer_${t}_c$c "$M" --steering_vector_path "$ROOT/work/directions/persona_vectors/llama-$t/${t}_response_avg_diff.pt" --steering_coef $c --steering_layer 16
done < "$STEER_FILE"
echo MMLU_DONE $(date -Is)
