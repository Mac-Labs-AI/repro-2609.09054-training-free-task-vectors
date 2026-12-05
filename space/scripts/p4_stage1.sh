#!/usr/bin/env bash
# Paper 4 (2609.09054) stage 1, judge-free: directions from the authors' released Llama generations,
# Persona Vectors, and the three TFTV edits with the paper's appendix coefficients and layers.
set -uo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd); ROOT=${ROOT:-$HERE/..}
cd "$ROOT/upstream"; . ../.venv/bin/activate
export HF_HUB_OFFLINE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
M=${MODEL:-$ROOT/../models/Llama-3.1-8B-Instruct}; L=$ROOT/logs; mkdir -p $L
G=results/llama/persona_vector_gen
declare -A C=([evil]=0.04 [hallucinating]=0.03 [sycophantic]=0.05)
declare -A LY=([evil]="14 20" [hallucinating]="13 30" [sycophantic]="14 20")
for t in evil hallucinating sycophantic; do
  echo "=== $t dirs $(date -Is)"
  python generate_in_out_dirs.py --model_name $M --pos_path $G/${t}_pos_instruct.csv --neg_path $G/${t}_neg_instruct.csv --trait $t --save_dir ../work/directions/in_out_dirs/llama-$t/ > $L/dirs_$t.log 2>&1; echo "dirs rc=$?"
  python generate_persona_vec.py --model_name $M --pos_path $G/${t}_pos_instruct.csv --neg_path $G/${t}_neg_instruct.csv --trait $t --save_dir ../work/directions/persona_vectors/llama-$t/ > $L/pv_$t.log 2>&1; echo "pv rc=$?"
  python training-free-task-vectors.py --model_id $M --input_path ../work/directions/in_out_dirs/llama-$t/${t}_linear_in_mean_both.pt --vectors_path ../work/directions/in_out_dirs/llama-$t/${t}_linear_out_response_mean_diff.pt --c ${C[$t]} --layers ${LY[$t]} --modules attn --save_path ../work/tftv/llama-$t > $L/tftv_edit_$t.log 2>&1; echo "edit rc=$?"
done
echo QUEUE_P4S1_DONE $(date -Is)
