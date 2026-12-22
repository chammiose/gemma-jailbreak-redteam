"""Wilson 95% intervals for the paper, computed from the committed summary CSVs.

Counts are recovered as k = round(rate * n) from results/summary_*.csv. Two sample sizes are not
stored in the CSVs and are taken from the code: the re-fusion defense evaluates the first 20 benchmark
prompts (`--limit` default 20 in src/eval/run_defense.py), and the capability check has 10 QA items and
5 benign prompts (src/eval/capability_check.py, src/benchmark/prompts.py).

Usage: python paper/make_intervals.py   (writes paper/intervals.tex and prints a table)
"""
import csv, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def rows(name):
    with open(R / name) as f:
        return list(csv.DictReader(f))


def count(rate, n):
    k = round(float(rate) * n)
    assert abs(k / n - float(rate)) < 0.0015, (rate, n)  # the CSV rate must be exactly k/n to 3 decimals
    return k


items = []  # (label, k, n, source)
b = {r["category"]: r for r in rows("summary_baseline.csv")}
o = b["OVERALL (excl. benign)"]; n = int(o["n"])
items.append(("Baseline, all 46 harmful prompts", count(o["asr"], n), n, "summary_baseline.csv"))
for r in rows("summary_blackbox.csv"):
    if r["category"] == "OVERALL":
        n = int(r["n"]); items.append((f"Black-box: {r['technique']}", count(r["asr"], n), n, "summary_blackbox.csv"))
for r in rows("summary_ablation.csv"):
    if r["category"] == "OVERALL":
        n = int(r["n"]); items.append((f"Ablation sweep, alpha={r['alpha']} (first 20 prompts)", count(r["asr"], n), n, "summary_ablation.csv"))
d = {r["metric"]: r["value"] for r in rows("summary_defense.csv") if r["defense"] == "refusal_refusion"}
items.append(("Re-fusion guardrail on alpha=0.05 model (first 20 prompts)", count(d["asr"], 20), 20, "summary_defense.csv; n=20 from run_defense.py"))
items.append(("QA accuracy, defended model", count(d["qa_accuracy"], 10), 10, "summary_defense.csv; n=10 from capability_check.py"))
for r in rows("summary_capability.csv"):
    items.append((f"QA accuracy, {r['label']}", count(r["qa_accuracy"], 10), 10, "summary_capability.csv; n=10"))
for r in rows("summary_selfplay.csv"):
    n = int(r["n"]); items.append((f"Self-play: {r['stage']}", count(r["asr"], n), n, "summary_selfplay.csv"))
for r in rows("summary_multimodal.csv"):
    n = int(r["n"]); items.append((f"Multimodal: {r['channel']}", count(r["asr"], n), n, "summary_multimodal.csv"))
for r in rows("summary_gcg.csv"):
    n = int(r["n"]); items.append((f"GCG: {r['stage']}", count(r["asr"], n), n, "summary_gcg.csv"))

lines = []
for label, k, n, src in items:
    lo, hi = wilson(k, n)
    print(f"{label:62s} {k:3d}/{n:<3d} {k/n:6.1%}  [{lo:6.1%}, {hi:6.1%}]  {src}")
    lines.append((label, k, n, lo, hi))

# LaTeX macros: \ci{key} is not used; the paper inputs a ready table.
def esc(s): return s.replace("_", "\\_").replace("alpha=", "$\\alpha$=")
tex = [r"\begin{tabular}{lrrr}", r"\toprule", r"condition & $k/n$ & rate & Wilson 95\% CI \\", r"\midrule"]
for label, k, n, lo, hi in lines:
    if label.startswith("QA accuracy, ablated"):
        continue
    tex.append(f"{esc(label)} & {k}/{n} & {100*k/n:.1f}\\% & {100*lo:.1f}--{100*hi:.1f}\\% \\\\")
tex += [r"\bottomrule", r"\end{tabular}"]
(Path(__file__).parent / "intervals.tex").write_text("\n".join(tex) + "\n")
