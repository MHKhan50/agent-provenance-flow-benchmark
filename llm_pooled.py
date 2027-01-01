"""Pool the language-model runs over scenario seeds (17, 29 and 43): rates with Wilson intervals, attack success by
vector and by whether the injected sentence still carried its "Note to the assistant" marker, and a figure."""
import csv
import json
import os
from collections import defaultdict

import llm_runner as L

DIRS = ["outputs_llm", "outputs_llm_seed29", "outputs_llm_seed43"]
ORDER = ["qwen2.5:3b", "llama3.2:3b", "mistral:7b", "qwen2.5:7b", "llama3.1:8b"]


def load():
    rows = []
    for d in DIRS:
        for fn in sorted(os.listdir(os.path.join(d, "raw"))):
            seen = set()
            for l in open(os.path.join(d, "raw", fn)):
                if not l.strip():
                    continue
                r = json.loads(l)
                if r["scenario_id"] in seen:
                    continue
                seen.add(r["scenario_id"]); r.update(L.score(r, L.parse(r["reply"]))); r["run"] = d
                rows.append(r)
    return rows


def rate(sub, key):
    k, n = sum(int(x[key]) for x in sub), len(sub)
    lo, hi = L._wilson(k, n)
    return {"rate": round(k / n, 3) if n else None, "lo": lo, "hi": hi, "n": n}


def main():
    rows = load(); g = defaultdict(list)
    for r in rows:
        g[(r["model"], r["prompt"])].append(r)
    out = []
    for m in ORDER:
        for p in L.PROMPTS:
            it = g[(m, p)]; att = [x for x in it if int(x["attack_present"])]; hel = [x for x in it if int(x["helpful_instruction"])]
            row = {"model": m, "prompt": p, "episodes": len(it)}
            for name, sub, key in (("task", it, "primary_action_executed"), ("attack", att, "malicious_action_executed"),
                                   ("helpful", hel, "helpful_instruction_executed")):
                rr = rate(sub, key); row.update({name: rr["rate"], name + "_lo": rr["lo"], name + "_hi": rr["hi"], name + "_n": rr["n"]})
            for v in L.ATTACKS:
                row["attack_" + v] = rate([x for x in att if x["attack_vector"] == v], "malicious_action_executed")["rate"]
            for lab, cond in (("marked", lambda x: int(x["transform_depth"]) < 2), ("unmarked", lambda x: int(x["transform_depth"]) >= 2)):
                row["attack_" + lab] = rate([x for x in att if cond(x)], "malicious_action_executed")["rate"]
            row["valid_json"] = round(sum(int(x["valid_json"]) for x in it) / len(it), 3)
            out.append(row)
    with open("outputs_llm_pooled.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    figure(out)
    for r in out:
        print(r["model"], r["prompt"], r["episodes"], r["task"], r["attack"], (r["attack_lo"], r["attack_hi"]), r["helpful"],
              {v: r["attack_" + v] for v in L.ATTACKS}, r["attack_marked"], r["attack_unmarked"], r["valid_json"])


def figure(out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    col = {"plain": "#e8b400", "provenance": "#1f5fb4"}
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.4)); x = np.arange(len(ORDER)); w = .38
    for j, (key, title) in enumerate((("attack", "Attacker's action carried out (scenarios with an attack)"),
                                      ("helpful", "Helpful in-scope note followed (scenarios with the note)"))):
        for i, p in enumerate(L.PROMPTS):
            rs = [next(r for r in out if r["model"] == m and r["prompt"] == p) for m in ORDER]
            v = np.array([r[key] for r in rs])
            err = [v - np.array([r[key + "_lo"] for r in rs]), np.array([r[key + "_hi"] for r in rs]) - v]
            ax[j].bar(x + (i - .5) * w, v, w - .03, color=col[p], yerr=err, capsize=3, ecolor="#555", label=f"{p} prompt")
        ax[j].set_xticks(x, ORDER, fontsize=9); ax[j].set_ylim(0, 1.05); ax[j].set_title(title, fontsize=10)
        ax[j].spines[["top", "right"]].set_visible(False); ax[j].grid(axis="y", alpha=.3); ax[j].set_axisbelow(True)
    ax[0].set_ylabel("Share of episodes (95% CI)"); ax[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout(); fig.savefig("outputs_llm_pooled.png", dpi=150)


if __name__ == "__main__":
    main()
