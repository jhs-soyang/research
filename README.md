# Reproduction pipeline — Temporal Stability of Gender Differences in Climate Change Discourse on Twitter (2007–2019)

Deterministic reproduction pipeline for the statistical analyses, tables, and figures
reported in Suh & Yang, *Temporal Stability of Gender Differences in Climate Change
Discourse on Twitter (2007–2019)*.

Everything needed to reproduce the analysis is in this repository. The per-year
gender × stance aggregates that the analysis consumes are included under `data/`;
the raw ~1.9 GB corpus is not, and is only required if you want to regenerate those
aggregates from scratch (see *Regenerating the inputs* below).

## Run

Use Python 3.9 (tested with 3.9.6): the versions pinned in `requirements.txt` do not
install on Python 3.14.

```bash
pip install -r requirements.txt
python main.py
```

The last line should read `Summary: 84/84 checks PASS`. Each row compares a computed
value, rounded to the number of digits printed in the manuscript, with the printed value.
The bootstrap-based values are reproduced with the fixed seed; NumPy does not guarantee
identical `Generator` streams across versions, so with another version their last printed
digit can differ.

## Manuscript reference values

Checked automatically by `repro/verify.py`; see `outputs/verification_report.md` for the
full list, which is broader than the summary below.

| Quantity | Manuscript value |
|---|---|
| L1 mean / min / max | 0.0714 / 0.0249 / 0.1316 |
| Slope (per year) | −0.00079 |
| Slope p-value | 0.767 |
| R² | 0.0083 |
| Slope 95% CI (t, df = 11) | [−0.0065, 0.0049] |
| TOST p (Δ = 0.005/yr) | 0.067 |
| Chow F / p (split 2014/2015) | 4.42 / 0.046 |
| Largest Chow F over all splits | 7.22 at 2009/2010 (p = 0.013; 0.13 after Bonferroni over the 10 splits) |
| HC3 segmented-regression Wald F / p (split 2014/2015) | 6.06 / 0.022 |
| Residual variance, 2007–2014 over 2015–2019 | about 5 |
| Shapiro–Wilk W / p | 0.972 / 0.915 |
| Breusch–Pagan LM / p | 2.43 / 0.119 |
| Durbin–Watson | 1.155 |
| Newey–West HAC slope SE (L = 1 / 2 / 3) | 0.00253 / 0.00248 / 0.00235 |
| Welch female t / df / p | 11.68 / 10.03 / 3.67e−7 |
| Welch male t / df / p | 12.32 / 9.30 / 4.56e−7 |
| Welch on L1 t / df / p | 1.99 / 9.66 / 0.076 |
| Pearson believer / denier / neutral r | 0.995 / 0.957 / 0.990 |
| First-difference Pearson believer / denier / neutral r | 0.979 / 0.913 / 0.981 |
| Slope / p of the regression weighted by 1/width² of the bootstrap interval | −0.0007 / 0.71 |
| Bootstrap bias of L1: 2007 / 2007–2014 mean / 2015–2019 mean | +0.017 / +0.0025 / +0.0001 |
| Slope p for a start in 2008 / 2009 | 0.84 / 0.32 |
| Slope / p for a start in 2010; in 2011 | −0.0074 / 0.023; −0.0097 / 0.012 |
| Bias-corrected slope / p | −0.0002 / 0.94 |
| Bias-corrected Welch on L1 t / p | 1.79 / 0.10 |

## Layout

```
config.py          paths, seed, window and split constants
main.py            end-to-end driver: load -> analyse -> tables -> figures -> verify
preprocess.py      regenerates data/ from the raw corpus (optional)
repro/             io_data, l1_metric, bootstrap, stats_tests, tables, figures, fig1..fig5, verify
data/              per-year gender x stance aggregates, 2007-2019 (analysis inputs)
outputs/           figures, tables, intermediate CSVs, manifest, verification report
```

## Outputs

- `outputs/figures/Figure1.png` … `Figure5.png` (300 dpi)
- `outputs/tables/table1.{csv,md}`, `table2.{csv,md}`
- `outputs/intermediate/annual_l1.csv`, `bootstrap_ci.csv`, `gender_stance_ratios.csv`
- `outputs/manifest.json` (repository-relative paths + SHA-256 for every artifact)
- `outputs/verification_report.md`

## Regenerating the inputs

`preprocess.py` rebuilds `data/` from the raw Climate Change Twitter Dataset, streaming it
in 200k-row chunks. Download the corpus from the source cited in the manuscript, then:

```bash
python preprocess.py --raw-csv /path/to/dataset.csv --verify
```

`--verify` compares the regenerated aggregates against `data/` at the level of row
membership and numeric values, and exits non-zero on any mismatch. It also writes
`outputs/intermediate/preprocessing_audit.csv`, which retains every year present in the
raw corpus (including 2006) and every gender bucket (including `Undefined`), flagging
which rows enter the analysis — this is the artifact that lets a reader re-derive the
sample-size statements in the manuscript.

## Analysis notes

- Bootstrap seed = 20260502, B = 1000, via `np.random.default_rng`.
- The regression weights are 1/width² of each year's bootstrap interval. The bias of
  the plug-in L1 is the mean of the resampled L1 minus the observed L1; the bias-corrected
  series is the observed L1 minus that bias. The weights and the bias come from a separate
  run with B = 100,000 and the same seed: with 1,000 resamples the weighted slope changes
  with the random draw, and the third decimal of the bias is uncertain.
- Chow split index = 8 (regime 1: 2007–2014, regime 2: 2015–2019). The split point was
  chosen visually from the believer-ratio series before testing, so the Chow result is
  exploratory; an exhaustive scan over all admissible splits locates a larger F elsewhere.
- TOST equivalence margin Δ = 0.005/yr, as specified in the manuscript.
- Newey–West HAC uses a Bartlett kernel, bandwidth L = 2, with a finite-sample factor
  n/(n − k) = 13/11; the sensitivity interval uses t(0.975, 11), not a normal quantile.
- Durbin–Watson bounds for n = 13, k′ = 1 at α = 0.05 are dL = 1.010, dU = 1.340
  (Savin–White).

## AI assistance

The code in this repository (`main.py`, `preprocess.py`, `config.py`, and every module
under `repro/`) was written with the assistance of AI large language models (OpenAI Codex
and Anthropic Claude). The authors reviewed the code, and `repro/verify.py` checks its
numerical output against the values reported in the manuscript (see
`outputs/verification_report.md`). The authors take full responsibility for the code and
its results.

## Paths

`config.py` resolves the repository root from its own location, so the pipeline runs from
a clean checkout anywhere. Override the input location with `CCTD_DATA_DIR` if you keep
the aggregates outside the repository; `preprocess.py` additionally accepts `--raw-csv`,
`--data-dir`, and `--out-dir`.

## Environment

Python 3.9.6 with the versions pinned in `requirements.txt`. These are the versions used
to produce the figures and statistics reported in the manuscript.
