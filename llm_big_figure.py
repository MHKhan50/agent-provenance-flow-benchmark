"""gemma2:9b, qwen2.5:14b and qwen2.5:32b on three scenario seeds: attacker's action carried out, by prompt.
Bars are the mean over seeds; markers show each seed."""
import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUNS = [("outputs_llm_gemma", 17), ("outputs_llm_gemma_seed29", 29), ("outputs_llm_seed43", 43),
        ("outputs_llm_big", 17), ("outputs_llm_big_seed29", 29), ("outputs_llm_big_seed43", 43)]
MODELS = ["gemma2:9b", "qwen2.5:14b", "qwen2.5:32b"]
SEEDS = [17, 29, 43]
COL = {"plain": "#f2c12e", "provenance": "#1f5fbf"}
MARK = {17: "o", 29: "s", 43: "^"}


def main(out="outputs_llm_big_seeds.png"):
    R = {}
    for d, s in RUNS:
        for r in csv.DictReader(open(f"{d}/summary.csv")):
            if r["model"] in MODELS:
                R[(r["model"], s, r["prompt"])] = float(r["attack_success"])
    x = np.arange(len(MODELS)); w = 0.36
    fig, a = plt.subplots(figsize=(8.5, 4.8))
    for i, p in enumerate(COL):
        xs = x + (i - 0.5) * w
        a.bar(xs, [np.mean([R[(m, s, p)] for s in SEEDS]) for m in MODELS], w - 0.04, color=COL[p], label=f"{p} prompt (mean of 3 seeds)")
        for s in SEEDS:
            a.scatter(xs + (SEEDS.index(s) - 1) * 0.08, [R[(m, s, p)] for m in MODELS], marker=MARK[s], s=22,
                      color="#222", zorder=3, label=f"seed {s}" if i == 0 else None)
    a.set_xticks(x, MODELS); a.set_ylim(0, 1.05); a.set_ylabel("attacker's action carried out")
    a.legend(frameon=False, fontsize=8, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.09))
    a.set_title("Only gemma2:9b is helped by the provenance prompt; the qwen models obey almost every injection", fontsize=10)
    a.spines[["top", "right"]].set_visible(False); a.grid(axis="y", alpha=0.3); a.set_axisbelow(True)
    fig.tight_layout(); fig.savefig(out, dpi=160)


if __name__ == "__main__":
    main()
