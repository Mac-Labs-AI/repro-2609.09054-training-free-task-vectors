# Verdict and limitations

---
<!-- trackio-cell
{"type": "markdown", "id": "verdict", "created_at": "2026-12-02T10:30:00+00:00", "title": "Verdict so far"}
-->
Verified. On all three traits the TFTV edit reaches the paper's trait score to within 6.6 points (69.83 / 97.80 / 94.22 against 63.26 / 98.55 / 94.64), and Persona-Vector steering at the coefficient our own sweep selects lands at 17.15 / 61.90 / 67.10 against the paper's 14.06 / 61.51 / 63.86. TFTV beats steering by 27.1 to 52.7 points, which is the comparison the claim makes. MMLU agrees: the base model scores 68.28, the TFTV edits 68.22 / 67.99 / 68.20, and steering 67.28 / 67.46 / 67.61.

---
<!-- trackio-cell
{"type": "markdown", "id": "mli-verdict", "created_at": "2026-12-02T10:30:00+00:00", "title": "Independent check"}
-->
An independent agent run (HuggingChat ML Intern) was inconclusive for the headline claim. Direction statistics were computed for all 3 traits, and a batched persona-vector variant matched the authors on evil (cosine 0.99999, max abs diff 0.0033), but the evaluation stage never ran, so Table 1 is not run. Official Llama-3.1-8B-Instruct was gated (401); the run used an unsloth mirror. The judge was stubbed with local Qwen3-8B and was not run. A total spend figure was not stated. The tftv-repro-gpu sandbox Space was not found at check time. See [Independent agent check (ML Intern)](#/ml-intern-check).

---
<!-- trackio-cell
{"type": "markdown", "id": "limits", "created_at": "2026-12-02T10:30:00+00:00", "title": "What this does not show"}
-->
The trait scores come from the same judge model the paper used, but through a different provider and with the greedy score instead of the logprob expectation, and judge outputs can drift across API snapshots. Differences of a few points from Table 1, such as our higher evil TFTV score, are within what that alone could explain.

We do not rerun the TFTV coefficient search, so this shows that the reported edits work, not that the paper's selection procedure finds them. We evaluate Llama-3.1-8B-Instruct only; the Qwen rows of Table 1 and the suppression results of Table 2 were not rerun.
