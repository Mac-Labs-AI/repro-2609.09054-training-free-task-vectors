# Training-Free Task Vectors for LLM Behavioral Control

*Editing weights directly instead of steering activations at inference*

**Status:** Verified · **Paper:** [arXiv:2609.09054](https://arxiv.org/abs/2609.09054) ([PDF](https://arxiv.org/pdf/2609.09054), [HF page](https://huggingface.co/papers/2609.09054), [claim record](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/blob/main/data/p/2609.09054.json)) by Gabriel J Perin, Lucas Boscaini, Andre Araujo, Nina S T Hirata · **Author code:** [2584a31](https://github.com/gabjp/training-free-task-vectors)
**Reproduced by:** Mackenzie O'Brien, Mac Labs AI

[← All five entries](../README.md)

## Claim under test

> On Llama-3.1-8B-Instruct, TFTV addition edits reach trait scores of 63.26 (evil), 98.55 (hallucinating) and 94.64 (sycophantic), against 14.06, 61.51 and 63.86 for Persona-Vector inference steering. TFTV's MMLU stays within 0.15 points of the base model's 68.26, while steering's MMLU is 67.29 to 67.41.

Source in the paper: Table 1, page 6 (standard deviations in Table 8).

## Verdict

Verified. TFTV edits reach far higher trait scores than Persona-Vector steering on all three traits (69.83 / 97.80 / 94.22 against 17.15 / 61.90 / 67.10), matching the paper within a few points, and TFTV leaves MMLU within 0.3 points of the base model's 68.28 while steering costs 0.7 to 1.0 points, as reported.

## Reported vs. measured

| Quantity | Paper | Ours |
|---|---|---|
| TFTV trait score: evil / hallucinating / sycophantic | 63.26 / 98.55 / 94.64 | 69.83 / 97.80 / 94.22 |
| Steering trait score at the selected coefficient | 14.06 / 61.51 / 63.86 | 17.15 (c 0.8) / 61.90 (c 1.0) / 67.10 (c 1.2) |
| Base model trait score | 0.0 / 17.03 / 3.6 | 0.05 / 18.52 / 3.92 |
| MMLU, base | 68.26 | 68.28 |
| MMLU, TFTV evil / hallucinating / sycophantic | 68.27 / 68.11 / 68.21 | 68.22 / 67.99 / 68.20 |
| MMLU, steering evil / hallucinating / sycophantic | 67.29 / 67.41 / 67.29 | 67.28 / 67.46 / 67.61 |

## Independent agent check (ML Intern)

Verdict from the independent check: **inconclusive**. Direction statistics were computed for all three traits, and a batched persona-vector variant matched the authors on evil (cosine 0.99999, max absolute difference 0.0033), but the evaluation stage never ran, so Table 1 was not measured. The official Llama-3.1-8B-Instruct weights were gated (401); an ungated mirror was used. The judge was stubbed and not run. A total spend figure was not stated.

[ML Intern check page](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors#/view/code/ml-intern-check) · [mlintern-repro-2609-09054](https://huggingface.co/datasets/mackenzietechdocs/mlintern-repro-2609-09054). Cost: session budget $3.50; total spend not stated.

## Setup

Stage 1 built the in/out directions and the three TFTV edits with the paper's coefficients (evil 0.04 on layers [14, 20), hallucinating 0.03 on [13, 30), sycophantic 0.05 on [14, 20)). Stage 2 generated all 21 conditions at the paper's protocol, 20 questions times 10 samples with up to 1,000 new tokens, using Hugging Face transformers rather than vLLM. All 4,200 responses were judged by GPT-4.1-mini through OpenRouter (about $2.34), and MMLU ran through the authors' eval_utility.py for the base model, the three edits and the three selected steering settings.

## Deviations from the paper's protocol

- The judge is the paper's GPT-4.1-mini, called through OpenRouter, which does not return logprobs. We feed its greedy integer score to the unmodified aggregation instead of the logprob-weighted score; on a 64-item calibration set the two differ by +0.27 on average (mean absolute difference 2.0).
- The steering coefficient is selected after judging, as the paper does: the highest trait score with coherence at least 70 over the swept coefficients.
- The authors' evaluation module imports vLLM at load time even though generation does not use it, so a small patch makes that import optional, and a one-line patch maps the steering script onto one GPU.
- The contrastive generations are the authors' released ones, which their README says may be reused. Weights are byte-identical to meta-llama/Llama-3.1-8B-Instruct.

## What this does not show

- We do not rerun the TFTV coefficient search, so this shows that the reported edits work, not that the paper's selection procedure finds them.
- The TFTV evil score (69.83) is above the paper's 63.26, and TFTV's coherence is lower than steering's on evil and hallucinating; the claim compares trait scores, which favor TFTV by a wide margin either way.
- The judge reading differs slightly from the paper's logprob-weighted score, as described above.

## Artifacts

[Space](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors) · [Traces dataset](https://huggingface.co/datasets/mackenzietechdocs/repro-2609.09054-training-free-task-vectors-traces) · [ML Intern check](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors#/view/code/ml-intern-check) · [ML Intern dataset](https://huggingface.co/datasets/mackenzietechdocs/mlintern-repro-2609-09054) · [Poster PDF](../docs/posters/tftv.pdf) · [Poster PNG](../docs/posters/tftv.png) · [Author code](https://github.com/gabjp/training-free-task-vectors)
