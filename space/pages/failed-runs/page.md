# Failed runs

---
<!-- trackio-cell
{"type": "markdown", "id": "failed", "created_at": "2026-12-02T10:30:00+00:00", "title": "Failed runs"}
-->
Two groups of runs failed on December 1, and both trace to one cause.

| Runs | When (ET) | Outcome | Cause |
|---|---|---|---|
| Persona Vectors, 3 traits | 10:01-11:02 AM | exit 1 | upstream device map requests GPU 1 on a one-GPU host: `CUDA error: invalid device ordinal` |
| Steering generation, 15 conditions | 12:16-2:19 PM | exit 1 | `FileNotFoundError` for `{trait}_response_avg_diff.pt`, the missing Persona Vector |
| Judge, first OpenRouter attempt | Dec 1, evening | no logprobs returned | OpenRouter serves GPT-4.1-mini without logprobs; switched to the greedy score (see Deviations) |
| Directions, TFTV edits, base and TFTV generation | 10:01 AM-2:19 PM | exit 0 | — |

The first-attempt logs are kept as `logs/pv_{trait}.log` and `logs/gen_steer_*_attempt1.log`. The recovery script `scripts/p4_fix_pv_steer.sh` applies patch 0002, rebuilds the three vectors (`logs/pv_{trait}_retry.log`) and regenerates only the missing steering conditions, leaving the finished base and TFTV generations untouched. Judge logs are in `logs/judge/`.

---
<!-- trackio-cell
{"type": "figure", "id": "fail-board", "created_at": "2026-12-02T10:30:00+00:00", "title": "Failure and recovery"}
-->
````html
<!doctype html><html><head><meta charset='utf-8'><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:#111827;background:#fff}
.card{border:1px solid #e5e7eb;border-radius:14px;padding:20px 22px;background:#fff}
.cap{color:#6b7280;font-size:12.5px;line-height:1.5;margin-top:10px}
.img{width:100%;height:auto;display:block;border-radius:8px}
.hero{display:flex;flex-direction:column;gap:14px}
.eyebrow{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:#6b7280;font-weight:600}
.htitle{font-size:21px;font-weight:700;line-height:1.25;margin:0}
.byline{font-size:13px;color:#4b5563}
.badge{display:inline-flex;align-items:center;gap:6px;font-weight:700;font-size:12px;letter-spacing:.06em;padding:5px 11px;border-radius:999px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.tile{border:1px solid #e5e7eb;border-radius:12px;padding:12px 14px;background:#f9fafb}
.tile .k{font-size:11.5px;color:#6b7280;line-height:1.35}
.tile .v{font-size:20px;font-weight:700;margin-top:4px;font-variant-numeric:tabular-nums}
.tile .s{font-size:11.5px;color:#6b7280;margin-top:2px}
.claim{border-left:3px solid #4f46e5;background:#eef2ff;padding:10px 14px;border-radius:0 10px 10px 0;font-size:13.5px;line-height:1.55;color:#1f2937}
.flow{display:flex;flex-direction:column;gap:12px}
.lane{display:flex;align-items:stretch;gap:0;flex-wrap:nowrap}
.lane-label{writing-mode:vertical-rl;transform:rotate(180deg);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:#6b7280;font-weight:600;padding:0 8px 0 0;text-align:center}
.node{flex:1 1 0;min-width:0;overflow-wrap:anywhere;border:1px solid #d1d5db;border-radius:12px;padding:10px 12px;background:#fff;font-size:12.5px;line-height:1.4}
.node b{display:block;font-size:12.5px;margin-bottom:3px}
.node .d{color:#4b5563;font-size:11.5px}
.node.paper{background:#f3f4f6}
.node.ours{border-color:#a5b4fc;background:#eef2ff}
.node.ok{border-color:#6ee7b7;background:#ecfdf5}
.node.fail{border-color:#fca5a5;background:#fef2f2}
.node.wait{border-color:#fcd34d;background:#fffbeb}
.node.idle{border-style:dashed;background:#fafafa;color:#6b7280}
.arrow{flex:0 0 26px;display:flex;align-items:center;justify-content:center;color:#9ca3af;font-size:18px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:#4b5563;margin-top:4px}
.legend span:before{content:'';display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px;background:var(--c);border:1px solid var(--b)}
.grid{display:grid;gap:4px;font-size:11.5px}
.grid .h{font-weight:600;color:#374151;text-align:center;padding:4px}
.grid .r{font-weight:600;color:#374151;padding:6px 4px}
.grid .c{border-radius:6px;padding:6px 4px;text-align:center;font-weight:600}
.c.ok{background:#d1fae5;color:#065f46}.c.fail{background:#fee2e2;color:#991b1b}.c.wait{background:#fef3c7;color:#92400e}.c.run{background:#dbeafe;color:#1e3a8a}.c.idle{background:#f3f4f6;color:#6b7280}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.step{border-radius:12px;padding:12px;border:1px solid #e5e7eb}
.step .n{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase}
.step .t{font-size:13px;font-weight:600;margin-top:4px}
.step .d{font-size:11.5px;color:#4b5563;margin-top:4px;line-height:1.4}
.step.ok{background:#ecfdf5;border-color:#a7f3d0}.step.ok .n{color:#047857}
.step.run{background:#eff6ff;border-color:#bfdbfe}.step.run .n{color:#1d4ed8}
.step.wait{background:#fffbeb;border-color:#fde68a}.step.wait .n{color:#b45309}
.step.idle{background:#f9fafb}.step.idle .n{color:#6b7280}
.step.fail{background:#fef2f2;border-color:#fecaca}.step.fail .n{color:#b91c1c}
</style></head><body>
<style>
.tl{position:relative;padding-left:4px}
.tl-row{display:grid;grid-template-columns:138px 22px 1fr;gap:0 10px;align-items:start;min-height:52px}
.tl-when{font-size:11.5px;color:#6b7280;text-align:right;padding-top:2px;font-variant-numeric:tabular-nums;line-height:1.35}
.tl-dot{position:relative;height:100%}
.tl-dot:before{content:'';position:absolute;left:10px;top:0;bottom:-4px;width:2px;background:#e5e7eb}
.tl-row:last-child .tl-dot:before{display:none}
.tl-dot i{position:absolute;left:3px;top:2px;width:16px;height:16px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1.5px var(--b);background:var(--c)}
.tl-body{padding-bottom:12px}
.tl-t{font-size:13.5px;font-weight:650;color:#111827;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tl-d{font-size:12px;color:#4b5563;margin-top:2px;line-height:1.45}
.pill{font-size:10.5px;font-weight:700;letter-spacing:.04em;padding:2px 8px;border-radius:999px;text-transform:uppercase}
.costgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.cost{border:1px solid #e5e7eb;border-radius:12px;padding:12px 14px;background:linear-gradient(180deg,#fff,#f9fafb)}
.cost .k{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#6b7280;font-weight:600}
.cost .v{font-size:22px;font-weight:750;margin-top:4px;color:#111827;font-variant-numeric:tabular-nums}
.cost .s{font-size:11.5px;color:#6b7280;margin-top:3px;line-height:1.35}
.cost.hl{border-color:#a5b4fc;background:linear-gradient(180deg,#fff,#eef2ff)}
.meter{height:10px;border-radius:99px;background:#f3f4f6;overflow:hidden;margin-top:8px}
.meter b{display:block;height:100%;background:#4f46e5;border-radius:99px}
.issues{display:grid;grid-template-columns:repeat(auto-fit,minmax(255px,1fr));gap:10px}
.iss{border:1px solid #e5e7eb;border-left:4px solid var(--a);border-radius:10px;padding:11px 13px;background:#fff}
.iss .h{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.iss .t{font-size:13px;font-weight:650;color:#111827;line-height:1.3}
.iss .d{font-size:11.8px;color:#4b5563;margin-top:5px;line-height:1.45}
.iss .f{font-size:11.5px;margin-top:6px;color:#374151}
.iss .f b{color:#111827}
.sum{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.sum span{font-size:12px;border-radius:999px;padding:4px 10px;background:#f3f4f6;color:#374151}
.svgwrap svg{width:100%;height:auto;display:block}
</style><div class='card'><div class='sum'><span>3 fixed</span></div><div class='issues'><div class='iss' style='--a:#059669'><div class='h'><div class='t'>Persona Vectors, 3 traits</div><span class='pill' style='color:#065f46;background:#d1fae5;white-space:nowrap'>fixed</span></div><div class='d'>CUDA error: invalid device ordinal (two-GPU map on one GPU), 10:01-11:02 AM.</div><div class='f'><b>Fix:</b> patch 0002; rebuilt 7:39-7:57 PM, all exit 0</div><div class='d' style='color:#059669;font-weight:600;margin-top:4px'>fixed</div></div><div class='iss' style='--a:#059669'><div class='h'><div class='t'>Steering generation, 15 conditions</div><span class='pill' style='color:#065f46;background:#d1fae5;white-space:nowrap'>fixed</span></div><div class='d'>FileNotFoundError for the missing Persona Vector, 12:16-2:19 PM.</div><div class='f'><b>Fix:</b> recovery regenerated 15 of 15</div><div class='d' style='color:#059669;font-weight:600;margin-top:4px'>fixed</div></div><div class='iss' style='--a:#059669'><div class='h'><div class='t'>Directions, edits, base and TFTV generation</div><span class='pill' style='color:#065f46;background:#d1fae5;white-space:nowrap'>fixed</span></div><div class='d'>Exited 0 on the first attempt.</div><div class='f'><b>Fix:</b> —</div><div class='d' style='color:#059669;font-weight:600;margin-top:4px'>fixed</div></div></div><div class='cap'>Both failure groups trace to one cause; first-attempt logs are kept as *_attempt1.log.</div></div></body></html>
````
