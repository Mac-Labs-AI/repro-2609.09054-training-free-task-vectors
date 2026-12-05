---
title: "Reproduction: Training-Free Task Vectors for LLM Behavioral Control"
emoji: 🎛️
colorFrom: pink
colorTo: indigo
sdk: static
app_file: index.html
pinned: false
short_description: "Verified: TFTV beats steering, Llama-3.1-8B"
tags:
  - reproduction
  - trackio-logbook
  - open-experiment
  - arxiv:2609.09054
  - steering
  - model-editing
  - persona-vectors
  - reproduction
models:
  - unsloth/Llama-3.1-8B-Instruct
---
# Reproduction: Training-Free Task Vectors for LLM Behavioral Control

Reproduction by Mackenzie Arevalo, Mac Labs AI. Status: **VERIFIED**.

Paper: [arXiv:2609.09054](https://arxiv.org/abs/2609.09054) ([PDF](https://arxiv.org/pdf/2609.09054), [Hugging Face paper page](https://huggingface.co/papers/2609.09054)) by Gabriel J Perin, Lucas Boscaini, Andre Araujo, Nina S T Hirata. Author code: [gabjp/training-free-task-vectors](https://github.com/gabjp/training-free-task-vectors/tree/2584a316a111a4fe2cbf8b38b27d4f661f655af9) at `2584a31`.

The Space is a static experiment logbook (layout after the author's ICML 2026 reproduction Space, built on the [Trackio](https://github.com/gradio-app/trackio) logbook viewer). Open the App tab for the write-up: executive summary, claim and method, setup, reported vs. measured results with charts, deviations, failed runs, verdict and limitations, and how to rerun.

| Path | Contents |
|---|---|
| `pages/` | the write-up, one Markdown page per section (rendered by `logbook.js`) |
| `run.sh` | single entry point for the reproduction |
| `scripts/` | our helper scripts and patches (author code is cloned at the pinned commit, not vendored) |
| `env/` | environment lock (`uv pip freeze`) and platform notes |
| `results/` | reported-vs-measured JSON and raw metric files |
| `logs/` | full stdout/stderr of every run, including failures (redacted) |
| `DEVIATIONS.md` | every difference from the paper's protocol |

Agent trace: [mackenzietechdocs/repro-2609.09054-training-free-task-vectors-traces](https://huggingface.co/datasets/mackenzietechdocs/repro-2609.09054-training-free-task-vectors-traces). Personal data (usernames, host names, home paths, network addresses, credentials) is removed from logs and traces before publishing.
