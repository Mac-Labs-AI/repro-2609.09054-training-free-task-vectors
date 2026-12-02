# Training-Free Task Vectors for LLM Behavioral Control

*Editing weights directly instead of steering activations at inference*

**Status:** In progress · **Paper:** [arXiv:2609.09054](https://arxiv.org/abs/2609.09054) ([HF page](https://huggingface.co/papers/2609.09054)) by Gabriel J Perin, Lucas Boscaini, Andre Araujo, Nina S T Hirata · **Author code:** [2584a31](https://github.com/gabjp/training-free-task-vectors)
**Reproduced by:** Mackenzie O'Brien, Mac Labs AI

[← All five entries](../README.md)

## Claim under test

> On Llama-3.1-8B-Instruct, TFTV addition edits reach trait scores of 63.26 (evil), 98.55 (hallucinating) and 94.64 (sycophantic), against 14.06, 61.51 and 63.86 for Persona-Vector inference steering. TFTV's MMLU stays within 0.15 points of the base model's 68.26, while steering's MMLU is 67.29 to 67.41.

Source in the paper: Table 1, page 6 (standard deviations in Table 8).

## Verdict

Pending. The runs are in progress, and this entry's verdict is set from its results files when they finish, not before.

## Reported vs. measured

| Quantity | Paper | Ours |
|---|---|---|
| TFTV trait score: evil / hallucinating / sycophantic | 63.26 / 98.55 / 94.64 | pending |
| Steering trait score: evil / hallucinating / sycophantic | 14.06 / 61.51 / 63.86 | pending |
| MMLU: base / TFTV / steering | 68.26 / within 0.15 / 67.29 to 67.41 | pending |

## Setup

Generation runs at the full protocol (20 questions times 10 samples per condition) with Hugging Face transformers rather than vLLM. Every response is saved together with the exact judge prompt, so scoring can run later in one command with the authors' unmodified judge code.

## Deviations from the paper's protocol

- Judge scoring (GPT-4.1-mini) is pending, not skipped. Until it runs, the trait-score cells read pending and the verdict cannot go beyond inconclusive for the trait half of the claim. The MMLU half does not need a judge.
- The authors' evaluation module imports vLLM at load time even though generation does not use it, so a small patch makes that import optional.
- The contrastive generations are the authors' released ones, which their README says may be reused. TFTV edits use the coefficients the paper reports, and the steering coefficient is selected after judging, as the paper does.
- Weights come from an ungated mirror of Llama-3.1-8B-Instruct, and the environment uses a newer torch than the authors' pin.

## What this does not show

- Nothing about the trait scores is established until judging runs. Saved generations are not a result.

## Artifacts

[Space](https://huggingface.co/spaces/mackenzietechdocs/repro-2609.09054-training-free-task-vectors) · [Traces dataset](https://huggingface.co/datasets/mackenzietechdocs/repro-2609.09054-training-free-task-vectors-traces) · [Author code](https://github.com/gabjp/training-free-task-vectors)
