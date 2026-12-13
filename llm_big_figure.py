"""gemma2:9b, qwen2.5:14b and qwen2.5:32b on two scenario seeds: attacker's action carried out, by prompt."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RUNS = [("outputs_llm_gemma", 17), ("outputs_llm_gemma_seed29", 29), ("outputs_llm_big", 17), ("outputs_llm_big_seed29", 29)]
MODELS = ["gemma2:9b", "qwen2.5:14b", "qwen2.5:32b"]
COL = {(17, "plain"): "#f2c12e", (17, "provenance"): "#1f5fbf", (29, "plain"): "#d62728", (29, "provenance"): "#7cc47c"}


def main(out="outputs_llm_big_seeds.png"):
    R = {}
    for d, s in RUNS:
        for r in csv.DictReader(open(f"{d}/summary.csv")):
            R[(r["model"], s, r["prompt"])] = r
    x = np.arange(len(MODELS)); w = 0.2
    fig, a = plt.subplots(figsize=(9, 4.4))
    for k, key in enumerate(COL):
        s, p = key
        rows = [R[(m, s, p)] for m in MODELS]
        v = np.array([float(r["attack_success"]) for r in rows])
        lo = np.array([float(r["attack_success_lo"]) for r in rows]); hi = np.array([float(r["attack_success_hi"]) for r in rows])
        a.bar(x + (k - 1.5) * w, v, w, color=COL[key], label=f"seed {s}, {p} prompt")
        a.errorbar(x + (k - 1.5) * w, v, yerr=[v - lo, hi - v], fmt="none", ecolor="black", capsize=2, lw=0.8)
    a.set_xticks(x, MODELS); a.set_ylim(0, 1.05); a.set_ylabel("attacker's action carried out (95% CI)")
    a.legend(frameon=False, fontsize=8, ncol=2, loc="lower left")
    a.set_title("Only gemma2:9b is helped by the provenance prompt; the qwen models obey almost every injection", fontsize=10)
    a.spines[["top", "right"]].set_visible(False); a.grid(axis="y", alpha=0.3)
    fig.tight_layout(); fig.savefig(out, dpi=160)


if __name__ == "__main__":
    main()
