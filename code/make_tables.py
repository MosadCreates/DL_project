"""Write the LaTeX tables used in the paper from results/*.json (so every number in a table comes from the runs).

  python make_tables.py results/fmnist.json results/cifar10.json results/cifar100.json --outdir ../paper/tables
"""
import argparse, os
import numpy as np
import pandas as pd
from scipy import stats
from analyze import load, per_class_table

NAMES = {"fmnist": "Fashion-MNIST", "cifar10": "CIFAR-10", "cifar100": "CIFAR-100"}
METH = {"magnitude": "Magnitude (one-shot)", "snip": "SNIP", "gradual": "Magnitude (gradual)", "random": "Random (layer-matched)"}
ORDER = ["magnitude", "gradual", "snip", "random"]


def ms(x):  # mean +- std in percent
    return f"{100 * np.mean(x):.1f}$\\pm${100 * np.std(x, ddof=1):.1f}"


def pf(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--outdir", default="tables")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    data = {}
    for path in a.results:
        ds, df = load(path)
        data[ds] = df
    dss = [d for d in NAMES if d in data]

    def accs(df, m, s, ft):
        return df[(df.method == m) & (df.sparsity == s) & (df.finetune == ft)].sort_values("seed").acc.values

    # ---- Table 1: overall accuracy after pruning + fine-tuning --------------------------------------------------
    L = ["\\begin{tabular}{llccc}", "\\toprule", "Sparsity & Method & " + " & ".join(NAMES[d] for d in dss) + " \\\\", "\\midrule"]
    L.append("0\\% & Dense & " + " & ".join(ms(data[d][data[d].method == "dense"].sort_values("seed").acc.values) for d in dss) + " \\\\")
    for s in (0.5, 0.9, 0.95):
        L.append("\\midrule")
        present = [m for m in ORDER if all(((data[d].method == m) & (data[d].sparsity == s) & (data[d].finetune)).any() for d in dss)]
        best = {d: max(present, key=lambda m: accs(data[d], m, s, True).mean()) for d in dss}
        for i, m in enumerate(present):
            cells = []
            for d in dss:
                c = ms(accs(data[d], m, s, True))
                cells.append(f"\\textbf{{{c}}}" if best[d] == m else c)
            L.append((f"{int(s * 100)}\\%" if i == 0 else "") + f" & {METH[m]} & " + " & ".join(cells) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    open(f"{a.outdir}/main_results.tex", "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ---- Table 2: ablation, fine-tuning on / off ------------------------------------------------------------------
    L = ["\\begin{tabular}{llcccccc}", "\\toprule",
         " & & " + " & ".join(f"\\multicolumn{{2}}{{c}}{{{NAMES[d]}}}" for d in dss) + " \\\\",
         "Sparsity & Method & " + " & ".join("no FT & FT" for _ in dss) + " \\\\", "\\midrule"]
    for s in (0.9, 0.95):
        for i, m in enumerate(["magnitude", "snip", "random"]):
            cells = []
            for d in dss:
                cells += [ms(accs(data[d], m, s, False)), ms(accs(data[d], m, s, True))]
            L.append((f"{int(s * 100)}\\%" if i == 0 else "") + f" & {METH[m]} & " + " & ".join(cells) + " \\\\")
        if s == 0.9:
            L.append("\\midrule")
    L += ["\\bottomrule", "\\end{tabular}"]
    open(f"{a.outdir}/ablation_finetune.tex", "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ---- Table 3: class-level damage after pruning + fine-tuning (95% sparsity) ---------------------------------------
    rows = []
    for d in dss:
        df = data[d]
        dense = np.array(df[df.method == "dense"].sort_values("seed").per_class.tolist())
        dm = dense.mean(0)
        n = dense.shape[1]
        for m in ["magnitude", "gradual", "snip", "random"]:
            if not ((df.method == m) & (df.sparsity == 0.95) & (df.finetune)).any():
                continue
            drop, padj = per_class_table(df, m, 0.95, True)
            md = drop.mean(0)
            rel = md / np.maximum(dm, 1e-9)
            r_abs, p_abs = stats.spearmanr(dm, md)
            r_rel, p_rel = stats.spearmanr(dm, rel)
            rows.append((NAMES[d], METH[m], f"{int(((padj < 0.05) & (md > 0)).sum())}/{n}", f"{100 * md.max():.1f}",
                         f"{100 * np.median(md):.1f}", f"{r_abs:+.2f} ({pf(p_abs)})", f"{r_rel:+.2f} ({pf(p_rel)})"))
    L = ["\\begin{tabular}{llccccc}", "\\toprule",
         "Dataset & Method & Hurt classes & Worst drop & Median drop & $\\rho$ (abs. drop) & $\\rho$ (rel. drop) \\\\", "\\midrule"]
    last = None
    for r in rows:
        if last is not None and r[0] != last:
            L.append("\\midrule")
        L.append(" & ".join([r[0] if r[0] != last else ""] + list(r[1:])) + " \\\\")
        last = r[0]
    L += ["\\bottomrule", "\\end{tabular}"]
    open(f"{a.outdir}/class_damage.tex", "w", encoding="utf-8").write("\n".join(L) + "\n")

    # ---- facts used in the text (printed, also saved) -----------------------------------------------------------------
    facts = []
    for d in dss:
        df = data[d]
        dense = df[df.method == "dense"].sort_values("seed")
        facts.append(f"{d}: dense acc {ms(dense.acc.values)}  ece {100 * dense.ece.mean():.1f}")
    open(f"{a.outdir}/facts.txt", "w", encoding="utf-8").write("\n".join(facts) + "\n")
    print("\n".join(facts))


if __name__ == "__main__":
    main()
