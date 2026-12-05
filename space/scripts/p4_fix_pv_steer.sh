#!/usr/bin/env bash
# Paper 4 recovery: the authors' generate_persona_vec.py hard-codes a two-GPU device map (max_memory {0,1}),
# which fails on a single-GPU host with "invalid device ordinal". Patch 0002 maps the model to GPU 0, then
# Persona Vectors are rebuilt and only the missing steering generations are produced (base/TFTV are kept).
set -uo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd); ROOT=${ROOT:-$HERE/..}
cd "$ROOT/upstream"; grep -q 'device_map={"": 0}' generate_persona_vec.py || patch -p1 < "$HERE/scripts/patches/0002-persona-vec-single-gpu.patch"
. ../.venv/bin/activate; export HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=${MODEL:-$ROOT/../models/Llama-3.1-8B-Instruct}; L=$ROOT/logs; G=results/llama/persona_vector_gen
for t in evil hallucinating sycophantic; do
  echo "=== $t pv (retry) $(date -Is)"
  python generate_persona_vec.py --model_name $M --pos_path $G/${t}_pos_instruct.csv --neg_path $G/${t}_neg_instruct.csv --trait $t --save_dir ../work/directions/persona_vectors/llama-$t/ > $L/pv_${t}_retry.log 2>&1; echo "pv rc=$?"
done
for f in $L/gen_steer_*_c*.log; do case $f in *_attempt1.log) ;; *) [ -f "${f%.log}_attempt1.log" ] || mv "$f" "${f%.log}_attempt1.log";; esac; done  # keep first-attempt failure logs
SKIP_EXISTING=1 bash "$HERE/scripts/p4_stage2_gen.sh" | sed 's/QUEUE_P4S2_DONE/STAGE2_RETRY_DONE/'
echo QUEUE_P4FIX_DONE $(date -Is)
