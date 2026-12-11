# Project timeline (from the Student Guide, with our status)

> UPDATE (professor's announcement): the **project discussion (talk + Q&A) is in Week 14, starting Sunday 20 Dec 2026**.
> So the guide's Day 28-30 talk dates (8-10 Dec) do not apply. The exact date and time of each team's slot is still to be confirmed.
> The final paper deadline is NOT stated in anything we have: the Guidelines say Week 12 (if weeks are consecutive, Week 12 would be
> 6-12 Dec and Week 13 13-19 Dec, which is an inference, not a fact), the guide says Day 26. Ask the professor for the exact date now.

**Convention we use: the Student Guide's days (Day 1 to Day 30).** It is the student-facing schedule for this 4-week project.
The Guidelines handout counts in semester weeks (Week 2, 4, 8, 12) and still has unfilled placeholders (dates, policies), so we
treat its weeks as the instructor's generic version. Confirm with the professor if the two ever disagree.

Day 1 = the day the guide was released. **Day 1 date: 11 Nov 2026 (assumed: the date of the professor's announcement; confirm on the course page).** Every date below is Day 1 plus the day number minus 1.

| Step | Guide day (Guidelines week) | What to hand in | Graded | Our status | Date |
|---|---|---|---|---|---|
| 1. Form team | by Day 3 (week 2) | team list of 3-4 on the course page | no | team of 4 formed: Mohamed Mosad, Peter Moawad, Abanob Yousry, Ahmed Tarek | 13 Nov 2026 |
| 2. Topic and venue | Days 1-5 | goes into the proposal | no | topic chosen (class-wise pruning damage); venue and fallback in the proposal | 11-15 Nov 2026 |
| 3. Proposal | Day 7 (week 4) | 1-page PDF in the course template | feedback only | draft in `proposal/proposal.tex`, to be pasted into the template and exported to PDF | 17 Nov 2026 (feedback by 19 Nov) |
| 4. Research | Days 8-25 | everything in Git | no | experiments, analysis, code and paper draft done | 18 Nov - 5 Dec 2026 |
| 5. Mock review | draft by Day 19 (week 8) | full draft PDF with main results | feedback only | full draft exists (`paper/main.pdf`); hand it in as the draft | 29 Nov 2026 (review back by 1 Dec) |
| 6. Final submission | Day 26 (week 12) | paper PDF + LaTeX source, repo link with the commit tagged, confidential peer evaluation from every member | **10 marks** | see the checklist below | to confirm with the professor (guide: 6 Dec if Day 1 = 11 Nov; Guidelines: Week 12) |
| 7. Presentation | Days 28-30 | 12-minute talk + 5 minutes Q&A, every member presents | **2 marks** (P1 team, P2 individual) | slides done (`slides/slides.pdf`); rehearse | Week 14, from Sun 20 Dec 2026 (slot to confirm) |
| 8. Venue (optional) | before the course grade deadline | proof of submission to the TA | bonus up to 10 | ICML 2027 full paper deadline 22 Jan 2027: compare with the grade deadline | ICML 2027 full paper 22 Jan 2027; course grade deadline: ask |

## Before the final submission (checklist from the guide)
- [ ] Paper compiles from the LaTeX source, no red TODO (the paper is TODO-free; keep the proposal's venue line checked)
- [ ] Main text at most 8 pages (now: ends on page 7)
- [x] Official template: the announcement attached only `main.pdf` (no LaTeX source). We asked the professor and he replied that our own LaTeX in main.pdf's layout is OK (5.5 x 9 in text block, Times 10pt, same section order).
- [ ] Contributions listed at the end of the Introduction, each backed by a result (done)
- [ ] Limitations, Author Contributions, LLM-Use Statement written (done); each member checks their own line is true
- [ ] Every reference checked against its source (arXiv ones verified; Holm 1979, Welch 1947 and Krizhevsky 2009 checked against Crossref/JSTOR/publisher pages)
- [ ] At least 3 seeds, mean +/- std (done: 5 seeds)
- [ ] Reproducibility checklist (Appendix A) answered (done)
- [ ] Repository link works, README reproduces every table and figure, **commit tagged** (do on the day: `git tag final-submission` then `git push origin final-submission`)
- [ ] Every member submitted their peer evaluation
- [ ] Every member has at least one commit under their own name (see `TEAM_PLAN.md`)

## Answers from the professor (by message)
- LaTeX layout: our own LaTeX in main.pdf's layout is OK.
- LLM-Use Statement: naming the tool is enough (so the statement only names Claude Code).
- Talk: he said to distribute the presentation among us as we see better (speaker order is in `TEAM_PLAN.md`).
- Still unanswered, to confirm: the exact final-submission deadline, and our team's date/time slot in Week 14 (from 20 Dec 2026).

## Before a venue submission (only if you go for the bonus)
Instructor approval; anonymous version (`\anonymoustrue`); anonymised code link; the venue's template, page limit and checklist;
OpenReview profiles for every author (new profiles can take about two weeks); proof of submission to the TA.
