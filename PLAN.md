# Project plan: which classes does pruning hurt?

## One-sentence idea
Pruning a network barely changes its average accuracy, but it may hurt some classes much more than others.
We test this carefully on small CNNs, separate real damage from seed noise, and check what predicts it.

## Closest papers (found by search; titles/IDs must still be verified on arXiv before citing)
- Hooker et al., "What Do Compressed Deep Neural Networks Forget?" (arXiv 1911.05248): the claim we test.
- Hooker et al., "Characterising Bias in Compressed Models" (follow-up on pruning and bias).
- Tran, Fioretto, Kim, "Pruning has a disparate impact on model accuracy" (arXiv 2205.13574).
- Paganini, "Prune Responsibly" (arXiv 2009.09936).
- "Undecayed Pruning" (arXiv 2206.02976): per-class recall shifts under pruning.

Honest novelty level: the topic is studied, so this is a "careful test of a published claim under new
conditions" (workshop level at best), not a new method. Our difference: (1) a random-pruning control and a
seed-noise baseline, so we only call a class "hurt" when the drop exceeds run-to-run variation;
(2) test whether dense-model class difficulty predicts the damage; (3) balanced small-scale datasets.

## Research questions
- RQ1: Is the per-class accuracy drop under pruning larger than seed-to-seed variation (non-uniform damage)?
- RQ2: Is it specific to magnitude pruning, or does random pruning at the same sparsity do the same? Does
  fine-tuning remove it? (ablations: method, sparsity, fine-tune on/off)
- RQ3: Which classes are hurt: is the drop predicted by the dense model's per-class accuracy / confusion?
  When does the finding fail (dataset, sparsity)?

## Setup (fixed before looking at test results)
- Data: Fashion-MNIST and CIFAR-10; last 5,000 training images = validation; official test set for reporting.
- Model: small 3-conv CNN, global unstructured pruning, sparsity 50/80/90/95%, fine-tune 5 epochs with fixed mask.
- Seeds: 5. Report mean +/- std. Model selection on validation only.
- Metrics: overall accuracy, per-class accuracy, per-class drop vs the dense model of the same seed, ECE.
- Stats: Welch t-test per class vs dense (as in Hooker et al.), with multiple-comparison correction.

## Compute estimate
Tiny: 5 seeds x 2 datasets x (1 dense + 2 methods x 4 sparsities x 2 fine-tune options) is about 170 short runs.
Expected about 1-2 hours on the RTX 5060, a few hours on CPU alone.

> UPDATE: the findings below are from earlier runs (without the gradual baseline) and are kept as a log.
> The final numbers are those in paper/ (generated from code/results/*.json by code/make_tables.py).
> Final protocol: methods = magnitude one-shot, magnitude gradual, SNIP, layer-matched random; datasets = Fashion-MNIST,
> CIFAR-10, CIFAR-100; 5 seeds. The paper and slides are written; open items are in the README / final message.

## Status
- [x] Literature search (references still need verification against arXiv pages)
- [x] Code: code/prune_classes.py (experiments), code/analyze.py (tables, figures)
- [x] Full runs finished: 5 seeds each on Fashion-MNIST and CIFAR-10 (about 5 min each on the RTX 5060)
      results in code/results/*.json, summary in code/figures/summary.csv, figures in code/figures/
- [ ] Interpret results, decide extra experiments (see "First findings")
- [ ] One-page proposal in the course template (template zip is on the course page, not in this folder)

## Design change made after the pilot (disclose in the paper)
The first random-pruning control (global random mask) collapsed to 10% accuracy at >=90% sparsity, so it
was uninformative. It was replaced by a layer-matched random mask (same kept weights per layer as magnitude
pruning, random positions). Decided after seeing 1 pilot seed.

## Findings after re-run with SNIP (v2; 5 seeds; code/figures_v2/summary.csv). Still preliminary.
- Final runs are results/*_v2.json (magnitude, SNIP, layer-matched random). The earlier results/fmnist.json and
  results/cifar10.json are superseded (random-method numbers differ slightly because the RNG stream changed).
- RQ1 (damage beyond seed noise): after fine-tuning at 95% sparsity, CIFAR-10 magnitude pruning is significantly worse
  than dense on all 10 classes (Welch, Holm), but unevenly: bird -6.0 points, truck -1.6. On Fashion-MNIST with
  magnitude pruning no class is significant (overall -0.9 points). Without fine-tuning the per-class pattern is
  dominated by seed noise or by collapse (models that predict few classes).
- RQ3 (difficulty predicts damage): Spearman between dense class accuracy and drop is negative after fine-tuning
  (hard classes lose more): CIFAR-10 magnitude 90/95% sparsity -0.84/-0.86 (p=0.002); SNIP 95% -0.64 (p=0.048);
  Fashion-MNIST magnitude 95% -0.54 (p=0.11, not significant), SNIP 95% -0.78 (p=0.008). p-values are uncorrected over
  many tests, so report as suggestive and correct for multiple comparisons in the paper.
  Without fine-tuning, strongly positive correlations occur only when the network has collapsed: not meaningful.
- RQ2: SNIP (global threshold) collapses earlier than magnitude without fine-tuning (Fashion-MNIST 90%: 49% vs 89%
  accuracy). Layer-matched random pruning is much worse than magnitude at equal sparsity even after fine-tuning
  (CIFAR-10 95%: 65.8% vs 79.1%).
- Caveats: one small CNN, one fine-tuning budget, 10-class datasets (CIFAR-100 run in progress), p-values uncorrected.

## CIFAR-100 results (5 seeds; code/figures_c100/, results/cifar100.json; 100 classes, dense acc about 51%)
- Without fine-tuning, damage is huge and mostly collapse: magnitude 90% sparsity -> 26% accuracy, 95% -> 10%;
  the absolute drop correlates positively with dense class accuracy (rho 0.62-0.97) because easy classes simply
  have more accuracy to lose. Not meaningful as "which classes are fragile".
- With fine-tuning, magnitude pruning at 90/95% loses 3.6/8.2 points overall. Classes significantly hurt
  (Welch, Holm): 0 of 100 at 90% sparsity and 12 of 100 at 95%. SNIP is worse (95%: -12.7 points, 49 classes).
- Absolute drop vs dense class accuracy (after fine-tuning): rho about -0.10 to -0.17 for magnitude, about 0 for SNIP:
  NO clear relation. This does NOT reproduce the strong 10-class correlations (-0.84 on CIFAR-10).
- Relative drop (drop / dense class accuracy) vs dense class accuracy (after fine-tuning), post-hoc check:
  CIFAR-100 magnitude 90/95%: rho -0.41/-0.61 (p<0.001); SNIP -0.35/-0.58; CIFAR-10 magnitude -0.90/-0.85;
  Fashion-MNIST magnitude -0.54 (p=0.11), SNIP 95% -0.82. So hard classes lose a larger FRACTION of their accuracy,
  although not a larger absolute amount. The relative metric was added after seeing the absolute result:
  report both and say so in the paper (post-hoc analysis).
- Honest story so far: (1) fine-tuning removes most class-level damage; (2) without fine-tuning the "damage" is
  mostly network collapse; (3) what remains is proportionally larger for hard classes; (4) the metric choice matters.
