# Training-Free Task Vectors for LLM Behavioral Control

*Editing weights directly instead of steering activations at inference*

**Status:** In progress · **Paper:** [arXiv:2609.09054](https://arxiv.org/abs/2609.09054) ([PDF](https://arxiv.org/pdf/2609.09054), [HF page](https://huggingface.co/papers/2609.09054), [claim record](https://huggingface.co/spaces/Neurips-2026-MLIntern-Repro/papers/blob/main/data/p/2609.09054.json)) by Gabriel J Perin, Lucas Boscaini, Andre Araujo, Nina S T Hirata · **Author code:** [2584a31](https://github.com/gabjp/training-free-task-vectors)
**Reproduced by:** Mackenzie O'Brien, Mac Labs AI

[← All five entries](../README.md)

## Claim under test

> On Llama-3.1-8B-Instruct, TFTV addition edits reach trait scores of 63.26 (evil), 98.55 (hallucinating) and 94.64 (sycophantic), against 14.06, 61.51 and 63.86 for Persona-Vector inference steering. TFTV's MMLU stays within 0.15 points of the base model's 68.26, while steering's MMLU is 67.29 to 67.41.

Source in the paper: Table 1, page 6 (standard deviations in Table 8).

## Verdict

Pending. The claim compares trait scores and MMLU between TFTV and steering, and we have measured neither. The TFTV arm is ready for judging; the steering arm is being regenerated after a device-map bug in the author code.

## Reported vs. measured

| Quantity | Paper | Ours |
|---|---|---|
| TFTV trait score: evil / hallucinating / sycophantic | 63.26 / 98.55 / 94.64 | generations saved; judging pending |
| Steering trait score: evil / hallucinating / sycophantic | 14.06 / 61.51 / 63.86 | generation rerunning; judging pending |
| MMLU: base / TFTV / steering | 68.26 / within 0.15 / 67.29 to 67.41 | not yet run |

## Independent agent check (ML Intern)

Verdict from the independent check: **inconclusive**. Direction statistics were computed for all three traits, and a batched persona-vector variant matched the authors on evil (cosine 0.99999, max absolute difference 0.0033), but the evaluation stage never ran, so Table 1 was not measured. The official Llama-3.1-8B-Instruct weights were gated (401); an ungated mirror was used. The judge was stubbed and not run. A total spend figure was not stated.

[ML Intern check page](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors#/view/code/ml-intern-check) · [mlintern-repro-2609-09054](https://huggingface.co/datasets/mackenzietechdocs/mlintern-repro-2609-09054). Cost: session budget $3.50; total spend not stated.

## Setup

Stage 1 built the in/out directions and the three TFTV edits with the paper's coefficients (evil 0.04 on layers [14, 20), hallucinating 0.03 on [13, 30), sycophantic 0.05 on [14, 20)). Stage 2 generates 21 conditions at the paper's protocol, 20 questions times 10 samples with up to 1,000 new tokens, using Hugging Face transformers rather than vLLM. Every response is saved with the exact judge prompt. The authors' steering script hard-codes a two-GPU device map, so a recovery run on one GPU is rebuilding the missing steering conditions.

## Deviations from the paper's protocol

- Judge scoring (GPT-4.1-mini) is pending, not skipped. Until it runs, the trait-score cells stay pending and the verdict cannot go beyond inconclusive for the trait half of the claim. The MMLU half does not need a judge.
- The authors' evaluation module imports vLLM at load time even though generation does not use it, so a small patch makes that import optional.
- The contrastive generations are the authors' released ones, which their README says may be reused. TFTV edits use the coefficients the paper reports, and the steering coefficient is selected after judging, as the paper does.
- Weights come from an ungated mirror of Llama-3.1-8B-Instruct, and the environment uses a newer torch than the authors' pin.
- A one-line patch maps the steering script onto one GPU after the authors' two-GPU device map failed with "invalid device ordinal".

## What this does not show

- Saved generations are not results. Until the judge runs, nothing here says whether TFTV reaches the reported trait scores or beats steering.
- The 10 of 21 condition count is a progress snapshot from 9:28 PM ET on December 1, not a finding.
- We do not rerun the TFTV coefficient search, so a later reproduction of Table 1 would show that the reported edits work, not that the paper's selection procedure finds them.

## Artifacts

[Space](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors) · [Traces dataset](https://huggingface.co/datasets/mackenzietechdocs/repro-2609.09054-training-free-task-vectors-traces) · [ML Intern check](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors#/view/code/ml-intern-check) · [ML Intern dataset](https://huggingface.co/datasets/mackenzietechdocs/mlintern-repro-2609-09054) · [Poster PDF](../docs/posters/tftv.pdf) · [Poster PNG](../docs/posters/tftv.png) · [Author code](https://github.com/gabjp/training-free-task-vectors)
