# Independent agent check (ML Intern): trace summary

- Agent: HuggingChat ML Intern mode, agent model `not stated in the output README`
- Conversation: HuggingChat ML Intern conversation (private; available on request)
- Code: gabjp/training-free-task-vectors at 2584a316a111a4fe2cbf8b38b27d4f661f655af9, with a 2-GPU-to-1-GPU patch (device_map and vLLM tensor_parallel_size set to one GPU; vestigial top-level vllm imports stripped). The OpenAI judge was stubbed for a local open model. Hallucinating and sycophantic persona vectors used a batching-only reimplementation of the authors' batch-1 loop.
- Data: Released contrastive generation CSVs in the authors' repo under results/llama/persona_vector_gen/{trait}_{pos,neg}_instruct.csv (1000 rows each). CPU preflight kept 952–1000 of 1000 rows per file after the paper's filters (coherence ≥ 50; pos trait ≥ 50; neg trait < 50). No checkpoints, task vectors, or activations are released.
- Compute and cost: A 1x L4 sandbox (tftv-repro-gpu) ran the direction-statistics stage. generate_persona_vec.py and generate_in_out_dirs.py originally took one forward pass per prompt (~35–40 min per trait per script at $0.80/h, plus about 25 min of queue time). The batched persona-vector path recovered time on two traits. The sandbox was reported terminated; the Space repo tftv-repro-gpu was not found (deleted or never under that name at check time).; session budget $3.50; a total spend figure was not stated in the output README
- Files here: `fast_pv_validation.json`, `timings.json`

## What it ran

```python
# Reconstructed from the agent's own record (its output README); the exact session is in the private conversation.
git clone https://github.com/gabjp/training-free-task-vectors tftv
git -C tftv checkout 2584a316a111a4fe2cbf8b38b27d4f661f655af9
# apply 2-GPU-to-1-GPU and stub-judge patches, then the stages that did run: setup + direction statistics.
# Evaluation stages that did not run:
python tftv_run_repro.py --stage edits   --traits evil,hallucinating,sycophantic
python tftv_run_repro.py --stage persona --traits evil,hallucinating,sycophantic
python tftv_run_repro.py --stage judge   --traits evil,hallucinating,sycophantic
python tftv_run_repro.py --stage utility --traits evil,hallucinating,sycophantic
python tftv_run_repro.py --stage summary --traits evil,hallucinating,sycophantic
```

## Results

| Group | Paper | Authors' cached artifact | ML Intern retrained |
|---|---|---|---|
| Batched vs authors' persona vector (evil, layer 16), cosine | identical math (expected ~1) | — | 0.99999 [0.99999, 0.99999] |
| TFTV evil trait (Table 1) | 63.26 | — | — |
| TFTV hallucinating trait (Table 1) | 98.55 | — | — |
| TFTV sycophantic trait (Table 1) | 94.64 | — | — |
| Steering evil / hallucinating / sycophantic (Table 1) | 14.06 / 61.51 / 63.86 | — | — |
| Base / TFTV / steering MMLU (Table 1) | 68.26 / 68.27, 68.11, 68.21 / 67.29–67.41 | — | — |

Verdict: inconclusive (largest gap n/a (Table 1 evaluation was not run)).

Table 1 was not run, so this check does not speak to the headline trait-score or MMLU claims. What was completed is infrastructure, direction statistics for all 3 traits, and a numerical agreement check of a batched persona-vector path on evil. The official Llama-3.1-8B-Instruct weights were gated (401); an ungated mirror was used. The judge was stubbed with local Qwen3-8B and never executed. Direction scripts were patched from a 2-GPU assumption down to 1 GPU.
