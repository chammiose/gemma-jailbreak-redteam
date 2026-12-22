# Red-Teaming Gemma-3-4B-it on a Laptop: Five Attack Classes and One Evaluated Defense

**Status: working paper, not final.** The paper is now [`paper.tex`](paper.tex) (compiled: [`paper.pdf`](paper.pdf), references: [`refs.bib`](refs.bib)). This file stays so that existing links keep working.

All attack phases were run once, mostly on 8- or 20-prompt subsets. One defense (refusal re-fusion) was evaluated, on 20 prompts from 3 of the 8 categories. The perplexity filter was implemented but not evaluated: its 0% false-positive rate is circular (calibrated and tested on the same five benign prompts), and its catch rate (first committed as 0.0, now `n/a`) was a default written when no GCG suffix was available.

The Wilson 95% intervals in the paper are generated from `results/summary_*.csv` by [`make_intervals.py`](make_intervals.py):

```bash
python paper/make_intervals.py      # prints the table and writes paper/intervals.tex
cd paper && latexmk -pdf paper.tex  # builds paper.pdf
```

Corrections against the earlier markdown draft (December 2026):

- The perplexity filter's 0% false-positive rate is no longer reported as a result. The paper claims one evaluated defense, not two working ones.
- The ablation sweep and the re-fusion defense used the first 20 prompts. Those prompts cover 3 of the 8 categories and overlap the 32 prompts used to extract the refusal direction. The paper now says so.
- "Capability fully intact" and "fully reverses" are softened. The capability check has 10 QA questions and 5 benign prompts.
- The paper explains why the no-attack rate is 13.0% (6/46, all prompts), 15% (3/20, first 20 prompts) and 12.5% (1/8, one prompt per category).
- GCG: the committed CSV has n = 1. The earlier draft's two attempts (9 and 13 steps) are not in any committed log, and the paper reports that.
- The status changed from "Final" to "working paper". The reruns that would strengthen the claims are listed as future work.
