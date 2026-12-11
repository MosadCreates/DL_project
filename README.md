# Which classes does pruning hurt?

Deep Learning course project. We test, on small CNNs, whether pruning damages some classes much more than
others (Hooker et al., 2019), judging every claim against seed-to-seed noise, with a layer-matched random-pruning
control and a second pruning criterion (SNIP).

Status: experiments and analysis done; paper in progress. See `PLAN.md` for the research questions, design decisions
and current findings, and `proposal/proposal.tex` for the one-page proposal.

## Setup
Python 3.11. All commands below are run from the `code/` folder.

```powershell
cd code
python -m venv .venv
.venv\Scripts\activate
pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128   # NVIDIA GPU
pip install numpy==2.4.6 scipy==1.17.1 pandas==3.0.6 matplotlib==3.11.2
```
(CPU only: `pip install torch torchvision` instead. See `requirements.txt` for the exact versions we used.)
Datasets (Fashion-MNIST, CIFAR-10, CIFAR-100, about 760 MB) download automatically into `code/data/` on first run.

## Reproduce
Seeds (0-4), architecture, optimiser settings and the sparsity grid are fixed in `configs/*.json`.

| Output | Command | Time on our laptop GPU |
|---|---|---|
| Fashion-MNIST raw results `results/fmnist.json` | `python prune_classes.py --config configs/fmnist.json --out results/fmnist.json` | about 8 min |
| CIFAR-10 raw results `results/cifar10.json` | `python prune_classes.py --config configs/cifar10.json --out results/cifar10.json` | about 9 min |
| CIFAR-100 raw results `results/cifar100.json` | `python prune_classes.py --config configs/cifar100.json --out results/cifar100.json` | about 15 min |
| Summary table `figures/summary.csv` and all figures `figures/*.png` | `python analyze.py results/fmnist.json results/cifar10.json results/cifar100.json --outdir figures` | seconds |
| Quick code check (synthetic data, no download) | `python prune_classes.py --config configs/smoke.json --out results/smoke.json` | about 10 s |

Figures produced by `analyze.py`:
- `figures/{fmnist,cifar10}_per_class_drop.png`: per-class accuracy drop of magnitude pruning, per sparsity, with and without fine-tuning (mean and std over 5 seeds).
- `figures/{fmnist,cifar10,cifar100}_difficulty_vs_drop.png`: dense per-class accuracy against per-class drop at 95% sparsity, for each pruning method.

## What the code does
`prune_classes.py`: for each seed, trains a dense 3-conv CNN (model selection on a held-out validation split of the
last 5,000 training images), then for each pruning method (global magnitude, SNIP, layer-matched random) and each
sparsity (50/80/90/95%) prunes it, optionally fine-tunes it 5 epochs with the mask fixed, and records test accuracy,
per-class accuracy and expected calibration error. Hyperparameters are fixed in the configs and nothing is tuned on the
test set.
`analyze.py`: per-class drop against the dense model of the same seed, Welch t-test per class with Holm correction,
Spearman correlation between dense class accuracy and drop (absolute, and a post-hoc relative version), figures.

## Compute used
One laptop: Intel i7-14650HX, 16 GB RAM, NVIDIA RTX 5060 Laptop GPU (8 GB). Total about 32 minutes for all reported runs.

## Layout
```
code/prune_classes.py   experiments        code/analyze.py   tables and figures
code/configs/           one JSON per dataset (+ smoke test)
code/results/           raw per-run results (JSON)       code/figures/   summary.csv and plots
proposal/               one-page proposal                PLAN.md         plan, decisions, findings
```
