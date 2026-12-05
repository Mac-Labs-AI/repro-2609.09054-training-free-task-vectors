# Setup and environment

---
<!-- trackio-cell
{"type": "markdown", "id": "setup", "created_at": "2026-12-02T10:30:00+00:00", "title": "Setup and environment"}
-->
Everything runs on one NVIDIA GB10 (aarch64, unified memory) with CUDA 13 wheels and torch 2.10.0+cu130, using HF transformers `generate` rather than vLLM. Base and TFTV generations took about 18-35 minutes per condition.

| Component | Pin |
|---|---|
| Author code | `gabjp/training-free-task-vectors` at `2584a31`, plus two patches in `scripts/patches/` |
| Model | `unsloth/Llama-3.1-8B-Instruct`; its safetensors are byte-identical to `meta-llama/Llama-3.1-8B-Instruct` (`results/model_identity/`) |
| Contrastive data | authors' `results/llama/persona_vector_gen` |
| Judge | `gpt-4.1-mini-2025-04-14` through OpenRouter (`openai/gpt-4.1-mini`), temperature 0, seed 0 |
| MMLU | lm-eval at `d6de816` (the authors pin an unreleased 0.4.13.dev0) |
| Environment | `env/requirements.lock.txt`, `env/PLATFORM.md` |

No API key was read during generation, and the judge key is read only from the environment and never logged: upstream `eval_persona.py` calls `config.setup_credentials()` at import time, so `gen_only.py` replaces the judge and config modules with inert stubs for this step.
