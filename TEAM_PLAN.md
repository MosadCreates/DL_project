# Team plan: who owns what

Talk order (12 min + 5 min Q&A, every member presents): **Mohamed, Peter, Ahmed, Abanob** (about 3 minutes each).
Mohamed opens (slides 2-3) and closes (limitations, take-aways). Slide speaker names are in `slides/slides.tex`.

The Author Contributions section of the paper (`paper/sections/contributions.tex`) is only true if each member really
does the tasks below. The graders check it against the Git history, the peer evaluations and the Q&A.
Claude Code was used as a tool for the code and the drafts (declared in the LLM-Use Statement), so the way to
own a part is to **read it, re-run it, change something real, commit it under your own name and be able to explain it**.

## Mohamed Mosad: topic, questions, framing (Introduction, Conclusion, Limitations; slides 2, 3, 10, 11)
- Roles: Conceptualization, Methodology, Writing - review & editing; keeps the repository and the final submission in order.
- Tasks: read the 4 closest papers (Hooker 2019 first); check every claim in the abstract/introduction against a number in
  the results; update `PLAN.md`/README at the end; tag the final commit.
- Be ready to answer: What is new compared with Hooker et al.? What did you change in the protocol after seeing results, and
  why is that disclosed? Why is this a workshop-level contribution? What are the main limitations?

## Peter Moawad: pruning implementation and protocol (Sections 3-4; slides 4, 5)
- Roles: Software, Methodology.
- Tasks: read `code/prune_classes.py` fully; re-run `configs/fmnist.json` and `configs/cifar10.json` on your machine and
  compare with `results/`; add something real (e.g. a unit test that a mask has the requested sparsity, or a docstring for
  every function) and commit it under your name.
- Be ready to answer: How does global magnitude pruning choose weights? How does SNIP score them? Why a layer-matched random
  control instead of a global random mask? How does gradual pruning work and why is the fine-tuning budget equal?
  Why is the mask re-applied after each step? Why is nothing tuned?

## Abanob Yousry: statistics and results (Section 5, Table 3; slides 8, 9)
- Roles: Formal analysis, Software.
- Tasks: read `code/analyze.py` and `code/make_tables.py`; recompute one row of Table 3 by hand or in a notebook and confirm
  the number; commit a small check (e.g. a notebook or test) under your name.
- Be ready to answer: Why a Welch test and Holm correction? What does "hurt class" mean? What is Spearman's rho and what do
  -0.71/-0.85/-0.68 say? Why is the relative drop needed and why is it post-hoc? Why is the absolute rho only -0.27 on CIFAR-100?

## Ahmed Tarek: data, figures, references, slides (Related Work, Appendix, figures; slides 6, 7)
- Roles: Investigation, Data curation, Visualization, Writing - review & editing.
- Tasks: re-run `configs/cifar100.json`; check the splits (last 5,000 training images = validation), dataset licences, and
  open every reference in `paper/refs.bib` on its arXiv/publisher page (the three non-arXiv ones were written from memory:
  Holm 1979, Welch 1947, Krizhevsky 2009); confirm the figures match `code/figures/`.
- Be ready to answer: How were splits made and why is the test set untouched? Why does fine-tuning matter so much (Table 2)?
  Why does gradual pruning not beat one-shot here? What is ECE and why is calibration better after pruning + fine-tuning (and what
  control is missing)?

## Everyone
- Make at least one commit of your own (clone, branch or push to main as agreed). Do not edit generated files in `paper/tables/` by hand.
- Fill in and submit your confidential peer evaluation of the other three.
- Read the whole paper once; any member can be asked about the overall method.

## How each member gets credit in Git
The repository history is evidence for the individual mark, so each member's own work should appear under their own name.
- **Best:** the owner adds each member as a collaborator (GitHub, Settings, Collaborators). Each member then runs, on their own machine:
  ```
  git clone https://github.com/MosadCreates/DL_project.git
  cd DL_project
  git config user.name "Your Name"
  git config user.email "the email of your GitHub account"
  # make your change, then:
  git add -A
  git commit -m "Describe what you did"
  git pull --rebase origin main
  git push
  ```
- **If one person has to push for the team:** commit the other member's real work with their name, e.g.
  `git commit --author="Peter Moawad <peter's GitHub email>" -m "..."`, or add the line `Co-authored-by: Name <email>` at the end of the commit message.
  Use this only for work that person actually did. Do not put someone's work under another name, and do not credit anyone for work they did not do.
