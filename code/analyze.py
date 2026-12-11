"""Turn results/*.json into tables and figures.

Per-class drop = dense per-class accuracy - pruned per-class accuracy (same seed, same test set).
A class is called 'hurt' only if its drop is significantly larger than 0 (Welch t-test vs the dense
runs, Holm-corrected over classes) -- i.e. larger than run-to-run seed noise.
"""
import argparse, json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

CLASSES = {
    "fmnist": ["T-shirt", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Boot"],
    "cifar10": ["plane", "car", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck"],
}


def load(path):
    d = json.load(open(path))
    return d["config"]["dataset"], pd.DataFrame(d["rows"])


def holm(p):
    p = np.asarray(p); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for rank, i in enumerate(o):
        run = max(run, (m - rank) * p[i]); adj[i] = min(1, run)
    return adj


def per_class_table(df, method, sparsity, ft):
    dense = np.array(df[df.method == "dense"].sort_values("seed").per_class.tolist())
    sel = df[(df.method == method) & (df.sparsity == sparsity) & (df.finetune == ft)].sort_values("seed")
    pr = np.array(sel.per_class.tolist())
    drop = dense - pr
    pvals = [stats.ttest_ind(dense[:, c], pr[:, c], equal_var=False).pvalue for c in range(dense.shape[1])]
    return drop, holm(pvals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--outdir", default="figures")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    summary = []
    for path in a.results:
        ds, df = load(path)
        dense_pc = np.array(df[df.method == "dense"].per_class.tolist())
        n = dense_pc.shape[1]
        names = CLASSES.get(ds, [])
        if len(names) != n:
            names = [str(i) for i in range(n)]
        dense_acc = df[df.method == "dense"].acc
        combos = df[df.method != "dense"][["method", "sparsity", "finetune"]].drop_duplicates().values.tolist()
        for method, s, ft in combos:
            drop, padj = per_class_table(df, method, s, ft)
            sel = df[(df.method == method) & (df.sparsity == s) & (df.finetune == ft)]
            mean_drop = drop.mean(0)
            r, rp = stats.spearmanr(dense_pc.mean(0), mean_drop)  # RQ3: does dense difficulty predict damage?
            rel = mean_drop / np.maximum(dense_pc.mean(0), 1e-9)  # post-hoc: fraction of the class's accuracy that is lost
            rr, rrp = stats.spearmanr(dense_pc.mean(0), rel)
            summary.append(dict(dataset=ds, method=method, sparsity=s, finetune=ft, n_seeds=len(sel),
                                acc_mean=sel.acc.mean(), acc_std=sel.acc.std(),
                                overall_drop=dense_acc.mean() - sel.acc.mean(),
                                worst_class=names[int(mean_drop.argmax())], worst_drop=mean_drop.max(),
                                best_class=names[int(mean_drop.argmin())], best_drop=mean_drop.min(),
                                n_classes_hurt=int(((padj < 0.05) & (mean_drop > 0)).sum()),
                                ece_mean=sel.ece.mean(), spearman_difficulty_vs_drop=r, spearman_p=rp,
                                spearman_rel=rr, spearman_rel_p=rrp))
        # figure 2 (any number of classes): does dense per-class difficulty predict the drop? (RQ3)
        # after fine-tuning, 95% sparsity; left = absolute drop, right = relative drop (drop / dense accuracy)
        methods_here = [m for m in ("magnitude", "gradual", "snip", "random") if m in set(df.method)]
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
        for m in methods_here:
            drop, _ = per_class_table(df, m, 0.95, True)
            x = dense_pc.mean(0) * 100
            ax[0].scatter(x, drop.mean(0) * 100, s=12, alpha=.7, label=m)
            ax[1].scatter(x, drop.mean(0) / np.maximum(dense_pc.mean(0), 1e-9) * 100, s=12, alpha=.7, label=m)
        for k, t in enumerate(["absolute drop (points)", "relative drop (% of the class's dense accuracy)"]):
            ax[k].axhline(0, color="k", lw=.5)
            ax[k].set_xlabel("dense per-class accuracy (%)"); ax[k].set_ylabel(t)
        ax[0].set_title(f"{ds}, 95% sparsity, with fine-tuning"); ax[1].legend(fontsize=8)
        plt.tight_layout(); plt.savefig(f"{a.outdir}/{ds}_difficulty_vs_drop.png", dpi=150); plt.close()
        if n != 10:
            continue
        # figure 1: per-class drop at each sparsity (magnitude, with fine-tuning)
        fig, ax = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
        for k, ft in enumerate([False, True]):
            for s in sorted(df[df.method == "magnitude"].sparsity.unique()):
                drop, _ = per_class_table(df, "magnitude", s, ft)
                ax[k].errorbar(range(n), drop.mean(0) * 100, yerr=drop.std(0, ddof=1) * 100, marker="o", ms=3,
                               capsize=2, label=f"{int(s * 100)}%")
            ax[k].axhline(0, color="k", lw=.5)
            ax[k].set_xticks(range(n)); ax[k].set_xticklabels(names, rotation=45, ha="right")
            ax[k].set_title(f"{ds}: magnitude pruning, {'with' if ft else 'without'} fine-tuning")
        ax[0].set_ylabel("per-class accuracy drop (points)"); ax[1].legend(title="sparsity")
        plt.tight_layout(); plt.savefig(f"{a.outdir}/{ds}_per_class_drop.png", dpi=150); plt.close()
    out = pd.DataFrame(summary)
    out.to_csv(f"{a.outdir}/summary.csv", index=False)
    pd.set_option("display.width", 200, "display.max_columns", 30)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
