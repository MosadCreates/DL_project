"""Which classes does pruning hurt?  One script, one config -> one results CSV.

Pipeline per (dataset, seed):
  1. train a dense small CNN                    (train split, early-stop on val)
  2. for each method in {magnitude, random} and sparsity s:
        prune globally to sparsity s, fine-tune with the mask fixed
  3. record overall accuracy, per-class accuracy, ECE on the TEST split
Hyperparameters are fixed in the config; nothing is tuned on the test set.
"""
import argparse, json, time, os
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


# ----------------------------------------------------------------- data ----
def load_data(name, root, device):
    """Returns dict of tensors on `device`: xtr,ytr,xva,yva,xte,yte (normalised)."""
    if name == "synthetic":  # only for a smoke test of the code, no download
        g = torch.Generator().manual_seed(0)
        n, c = 3000, 10
        y = torch.randint(0, c, (n,), generator=g)
        x = torch.randn(n, 1, 28, 28, generator=g) * 0.5
        for k in range(c):
            x[y == k, 0, 2 * k:2 * k + 3, :] += 2.0
        tr, va, te = slice(0, 2000), slice(2000, 2500), slice(2500, 3000)
        d = dict(xtr=x[tr], ytr=y[tr], xva=x[va], yva=y[va], xte=x[te], yte=y[te])
        return {k: v.to(device) for k, v in d.items()}, 1, 10
    from torchvision import datasets
    cls = {"fmnist": datasets.FashionMNIST, "cifar10": datasets.CIFAR10, "cifar100": datasets.CIFAR100}[name]
    tr = cls(root, train=True, download=True)
    te = cls(root, train=False, download=True)

    def to_t(ds):
        x = torch.as_tensor(np.asarray(ds.data), dtype=torch.float32) / 255.0
        x = x.unsqueeze(1) if x.ndim == 3 else x.permute(0, 3, 1, 2)
        return x, torch.as_tensor(np.asarray(ds.targets), dtype=torch.long)

    x, y = to_t(tr)
    xte, yte = to_t(te)
    mean, std = x.mean((0, 2, 3), keepdim=True), x.std((0, 2, 3), keepdim=True)
    x, xte = (x - mean) / std, (xte - mean) / std
    # fixed validation split: last 5000 training images (same for every seed)
    d = dict(xtr=x[:-5000], ytr=y[:-5000], xva=x[-5000:], yva=y[-5000:], xte=xte, yte=yte)
    return {k: v.to(device) for k, v in d.items()}, x.shape[1], int(y.max()) + 1


# ---------------------------------------------------------------- model ----
class SmallCNN(nn.Module):
    def __init__(self, in_ch, n_cls, width=32):
        super().__init__()
        self.c1 = nn.Conv2d(in_ch, width, 3, padding=1)
        self.c2 = nn.Conv2d(width, 2 * width, 3, padding=1)
        self.c3 = nn.Conv2d(2 * width, 4 * width, 3, padding=1)
        self.fc1 = nn.LazyLinear(256)
        self.fc2 = nn.Linear(256, n_cls)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.c1(x)), 2)
        x = F.max_pool2d(F.relu(self.c2(x)), 2)
        x = F.max_pool2d(F.relu(self.c3(x)), 2)
        return self.fc2(F.relu(self.fc1(x.flatten(1))))


def prunable(model):
    return [m for m in model.modules() if isinstance(m, (nn.Conv2d, nn.Linear))]


# -------------------------------------------------------------- pruning ----
def make_masks(model, sparsity, method, gen, d=None):
    """Global unstructured pruning of all conv/linear weights (biases kept)."""
    layers = prunable(model)
    if sparsity == 0:
        return [torch.ones_like(m.weight) for m in layers]
    if method not in ("magnitude", "random", "snip"):
        raise ValueError(method)
    if method == "snip":
        # second criterion: |weight * gradient| on one fixed batch of 1000 training images (SNIP, Lee et al. 2019)
        model.zero_grad()
        F.cross_entropy(model(d["xtr"][:1000]), d["ytr"][:1000]).backward()
        scores = torch.cat([(m.weight.detach() * m.weight.grad).abs().flatten() for m in layers])
        model.zero_grad()
    else:
        scores = torch.cat([m.weight.detach().abs().flatten() for m in layers])
    k = int(sparsity * scores.numel())
    thr = torch.kthvalue(scores, k).values
    masks, i = [], 0
    for m in layers:
        n = m.weight.numel()
        mk = (scores[i:i + n] > thr).float()
        if method == "random":
            # control: SAME number of kept weights in EVERY layer as magnitude pruning,
            # but which weights are kept is random (a global random mask would wipe out
            # the small layers and collapse the network, which is an uninformative control)
            perm = torch.randperm(n, generator=gen).to(mk.device)
            mk = mk[perm]
        masks.append(mk.view_as(m.weight))
        i += n
    return masks


def apply_masks(model, masks):
    with torch.no_grad():
        for m, mk in zip(prunable(model), masks):
            m.weight.mul_(mk)


# ------------------------------------------------------------- training ----
def augment(x, flip):
    if flip:
        m = torch.rand(x.shape[0], device=x.device) < 0.5
        x = torch.where(m.view(-1, 1, 1, 1), x.flip(3), x)
    return x


def train(model, d, epochs, lr, bs, wd, flip, masks=None, select_on_val=True):
    opt = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9, weight_decay=wd, nesterov=True)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * ((len(d["xtr"]) + bs - 1) // bs))
    best, best_state = -1, None
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(len(d["xtr"]), device=d["xtr"].device)
        for i in range(0, len(perm), bs):
            idx = perm[i:i + bs]
            loss = F.cross_entropy(model(augment(d["xtr"][idx], flip)), d["ytr"][idx])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            if masks is not None:
                apply_masks(model, masks)
        acc = evaluate(model, d["xva"], d["yva"])["acc"]
        if acc > best:  # model selection on VALIDATION only
            best, best_state = acc, {k: v.clone() for k, v in model.state_dict().items()}
    if select_on_val:
        model.load_state_dict(best_state)
    return best


@torch.no_grad()
def evaluate(model, x, y, n_cls=10, bins=15):
    model.eval()
    logits = torch.cat([model(x[i:i + 2000]) for i in range(0, len(x), 2000)])
    p = logits.softmax(1)
    conf, pred = p.max(1)
    correct = (pred == y).float()
    per_class = [correct[y == c].mean().item() for c in range(n_cls)]
    edges = torch.linspace(0, 1, bins + 1, device=x.device)
    ece = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            ece += m.float().mean().item() * abs(correct[m].mean().item() - conf[m].mean().item())
    return dict(acc=correct.mean().item(), per_class=per_class, ece=ece)


# ----------------------------------------------------------------- main ----
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, nargs="*", default=None)
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    seeds = a.seeds if a.seeds is not None else cfg["seeds"]
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    d, in_ch, n_cls = load_data(cfg["dataset"], cfg.get("data_root", "data"), dev)
    flip = cfg["dataset"].startswith("cifar")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    rows = []
    t0 = time.time()
    for seed in seeds:
        torch.manual_seed(seed); np.random.seed(seed)
        model = SmallCNN(in_ch, n_cls, cfg["width"]).to(dev)
        model(d["xtr"][:2])  # materialise lazy layer
        train(model, d, cfg["epochs"], cfg["lr"], cfg["bs"], cfg["wd"], flip)
        dense_state = {k: v.clone() for k, v in model.state_dict().items()}
        r = evaluate(model, d["xte"], d["yte"], n_cls)
        dense_acc = r["acc"]
        rows.append(dict(dataset=cfg["dataset"], seed=seed, method="dense", sparsity=0.0, finetune=False, **r))
        for method in cfg["methods"]:
            for s in cfg["sparsities"]:
                for ft in cfg["finetune_options"]:
                    if method == "gradual" and not ft:
                        continue  # gradual pruning is defined together with its fine-tuning
                    model.load_state_dict(dense_state)
                    gen = torch.Generator().manual_seed(1000 + seed)
                    if method == "gradual":
                        # strongest baseline: reach sparsity s in K steps (geometric density schedule), each step =
                        # global magnitude prune + 1 epoch fine-tune. Same total fine-tuning budget (K epochs) as one-shot.
                        K = cfg["ft_epochs"]
                        for i in range(1, K + 1):
                            s_i = 1 - (1 - s) ** (i / K)
                            masks = make_masks(model, s_i, "magnitude", gen, d)
                            apply_masks(model, masks)
                            train(model, d, 1, cfg["ft_lr"], cfg["bs"], cfg["wd"], flip, masks)
                    else:
                        masks = make_masks(model, s, method, gen, d)
                        apply_masks(model, masks)
                        if ft:
                            train(model, d, cfg["ft_epochs"], cfg["ft_lr"], cfg["bs"], cfg["wd"], flip, masks)
                    r = evaluate(model, d["xte"], d["yte"], n_cls)
                    rows.append(dict(dataset=cfg["dataset"], seed=seed, method=method, sparsity=s, finetune=ft, **r))
        print(f"seed {seed} done  dense acc={dense_acc:.4f}  elapsed {time.time() - t0:.0f}s", flush=True)
        with open(a.out, "w") as f:
            json.dump(dict(config=cfg, device=dev, rows=rows), f)


if __name__ == "__main__":
    main()
