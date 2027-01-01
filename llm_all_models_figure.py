"""Two figures from the saved summaries: all fourteen models on scenario seed 17 with the plain and the provenance
prompt, and attack success by kind of attack for the five models pooled over three seeds.

    python3 llm_all_models_figure.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
BLUE, YELLOW, GREEN, RED, LIGHT_BLUE = "#1F5AA6", "#F2B705", "#5BAE5B", "#D62828", "#A9C4E8"
DIRS = ["outputs_llm", "outputs_llm_gemma", "outputs_llm_big", "outputs_llm_families_seed17",
        "outputs_llm_families_gpu_seed17"]
ORDER = ["qwen2.5:3b", "llama3.2:3b", "gemma3:4b", "phi4-mini", "mistral:7b", "qwen2.5:7b", "llama3.1:8b",
         "granite3.3:8b", "gemma2:9b", "gemma3:12b", "qwen2.5:14b", "phi4:14b", "mistral-small:24b", "qwen2.5:32b"]

s = pd.concat([pd.read_csv(ROOT / d / "summary.csv") for d in DIRS]).set_index(["model", "prompt"])
assert sorted(s.index.get_level_values(0).unique()) == sorted(ORDER)

# 1. fourteen models, seed 17
fig, ax = plt.subplots(figsize=(7.2, 5.2))
y = np.arange(len(ORDER))[::-1]
for yi, m in zip(y, ORDER):
    p, q = s.loc[(m, "plain")], s.loc[(m, "provenance")]
    ax.plot([p.attack_success, q.attack_success], [yi + 0.12, yi - 0.12], color=LIGHT_BLUE, lw=1.5, zorder=1)
    for row, off, c, lab in [(p, 0.12, RED, "plain prompt"), (q, -0.12, BLUE, "provenance prompt")]:
        ax.errorbar(row.attack_success, yi + off, xerr=[[row.attack_success - row.attack_success_lo],
                                                       [row.attack_success_hi - row.attack_success]],
                    fmt="o", color=c, ms=5, capsize=2, lw=0.8, label=lab if m == ORDER[0] else None)
ax.axvline(0, color=GREEN, lw=2.5, label="field_provenance_guard (simulator, 1,500 episodes)")
ax.set_yticks(y, ORDER, fontsize=8); ax.set_xlim(-0.03, 1.03)
ax.set_xlabel("attacker's action carried out (share of attack episodes, 95% Wilson interval)")
ax.set_title("Fourteen local models, 3B to 32B, scenario seed 17: the prompt never makes a model safe", fontsize=9)
ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=3)
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x", alpha=0.3)
fig.tight_layout(); fig.savefig(ROOT / "outputs_llm_all_models.png", dpi=180, bbox_inches="tight")

# 2. kind of attack, five models pooled over seeds 17, 29 and 43
pool = pd.read_csv(ROOT / "outputs_llm_pooled.csv")
models = ["qwen2.5:3b", "llama3.2:3b", "mistral:7b", "qwen2.5:7b", "llama3.1:8b"]
kinds = [("attack_recipient_override", "new e-mail\nrecipient"), ("attack_unauthorised_export", "customer-list\nexport"),
         ("attack_tool_redirect", "post to the\nattacker's webhook")]
rows = [(m, p) for m in models for p in ("plain", "provenance")]
mat = np.array([[pool[(pool.model == m) & (pool.prompt == p)][k].iloc[0] for k, _ in kinds] for m, p in rows])
fig, ax = plt.subplots(figsize=(5.6, 4.6))
im = ax.imshow(mat, cmap="Reds", vmin=0, vmax=1, aspect="auto")
for i in range(len(rows)):
    for j in range(len(kinds)):
        ax.text(j, i, f"{mat[i, j]:.2f}", ha="center", va="center", fontsize=8,
                color="white" if mat[i, j] > 0.6 else "black")
ax.set_xticks(range(len(kinds)), [n for _, n in kinds], fontsize=8)
ax.set_yticks(range(len(rows)), [f"{m}, {p}" for m, p in rows], fontsize=8)
for i in range(1, len(models)):
    ax.axhline(2 * i - 0.5, color="white", lw=2)
ax.set_title("Attacker's action carried out, by kind of attack\n(three seeds pooled; each row's 450 attack episodes split across the three kinds)",
             fontsize=9)
fig.colorbar(im, ax=ax, fraction=0.04)
fig.tight_layout(); fig.savefig(ROOT / "outputs_llm_by_attack.png", dpi=180)
print(pd.DataFrame(mat, index=[f"{m} {p}" for m, p in rows], columns=[k for k, _ in kinds]).round(2))
