# Problem 431543540616: how many, and how varied, target spectra does transfer learning need for mid-infrared age grading of mosquitoes?

## Problem

**Sentence in the map (verbatim).** "Future studies should investigate the optimal quantities and diversity of training data necessary for transfer learning and the implications for broader generalisability to unseen datasets."

**Paper.** Mwanga et al., "Using transfer learning and dimensionality reduction techniques to improve generalisability of machine-learning predictions of mosquito ages from mid-infrared spectra", BMC Bioinformatics, 2023, doi:10.1186/s12859-022-05128-5 (OpenAlex W4315435406). Open access; full text read through Europe PMC (PMC9830685).

**Exact statement, as recovered from the source.** The abstract sentence above is complete (nothing was lost in extraction). The paper states the same gap twice more: "The optimal ratio of transfer learning data required to achieve best generalisability in predicting mosquito age class has yet to be determined, so future studies could investigate this gap" (Discussion), and "the optimal proportion of new data from target populations required for generalizability is still unknown, and warrants further optimisation" (Conclusion).

**Setting in the paper.** Female *Anopheles arabiensis* reared in two insectaries (Ifakara, Tanzania: 1720 spectra; Glasgow, UK: 1635 spectra after cleaning). Heads and thoraces scanned by ATR-FTIR, 4000 to 400 cm-1. Two age classes: 1 to 9 days and 10 to 17 days. Spectra are standardised and, optionally, reduced by PCA (8 components) or t-SNE. Models are trained on Ifakara and then "updated" with 33 (2%) or 82 (5%) randomly chosen Glasgow spectra. Reported accuracy on the remaining Glasgow spectra (their Table 1): 0.46 to 0.58 without the update; 0.97 to 1.00 with 33 spectra and 0.96 to 0.98 with 82 spectra (CNN, MLP on PCA, XGBoost with and without PCA; the t-SNE variants stay at 0.43 to 0.55).

## Status

`evidence added`

The check of the pipeline against the paper passed only in part. Within-insectary accuracy and the failure across insectaries are reproduced. The recovery after adding 2% or 5% of Glasgow spectra is **not** reproduced. The triage plan for this case asked that both published numbers be reproduced before any new curve is reported. That condition is not met, so the curves below are a description of what standard models do on the public spectra, and the evidence for the failed reproduction. They are not an extension of the paper's transfer result.

## Result

**Headline.** With the public spectra and scikit-learn models, boosted trees and an MLP on 8 PCA scores reproduce the paper's within-Ifakara accuracy (0.89 and 0.91; paper 0.90 and 0.91) and its failure on Glasgow (0.49 to 0.52; paper 0.46 to 0.58). Adding 33 Glasgow spectra gives at best 0.65 (0.63 with 8 components), against 0.97 to 1.00 in the paper. On Glasgow batches that share no collection or measurement date with the added spectra, accuracy rises from 0.51 with no Glasgow spectra to 0.61 with 200 per age class (the majority-class rate of that test set is 0.54); it is within 0.02 of that level from 50 (logistic regression) or 100 (gradient boosting) spectra per class, the Ifakara data do not help, and taking the added spectra from several dates or ages gains about 0.01 to 0.04 over one date or one age.

All accuracies are fractions of spectra classified into the right age class. "GB" is scikit-learn's histogram gradient boosting, "LR" logistic regression, "MLP" a two-layer perceptron. Tables T1 to T12 are generated from the result files by `code/make_tables_md.py`; all twelve are in `data/tables.md`, the main ones are copied below.

### 1. The data, and the gate

- The article's data availability statement names doi:10.5525/gla.researchdata.1235. The DOI resolves to the University of Glasgow Enlighten record "Rapid age-grading and species identification of natural mosquitoes for malaria surveillance" (the deposit of Siria et al. 2022; CC BY 4.0; "Visible to: Anyone"), which lists the BMC Bioinformatics paper as a related publication. It holds one ZIP of 211,104,715 bytes and a 3,944-byte Readme.
- **The ZIP as a whole is over the 150 MB limit and was not downloaded.** The server answers HTTP range requests, so I read the ZIP's central directory (7,618,737 bytes; 50,118 spectrum files, listed by folder in `data/deposit_listing_summary.csv`) and then fetched only the byte ranges of the 11,174 *An. arabiensis* laboratory spectra of the two insectaries: 2,076 files in "1.2. Scotland" and 9,098 in "1.3. Tanzania", 44,858,988 bytes in 59 requests. Each file's CRC-32 was checked against the directory. Downloads in the whole session come to about 53 MB. This is my reading of the gate (the limit protects the disk); it is the first thing to double-check.
- The deposit does not say which files the paper used. I reconstructed the two sets from the file names (species, country, age, feeding status, two dates, mosquito number):
  - **Ifakara.** One sugar-fed cohort has all 17 ages, about 100 mosquitoes per age, collected on 17 consecutive days (29 November to 15 December 2017) and scanned on 6 days (9 to 17 January 2018): 1,723 files. The cohort is identified by collection date minus age, which is my inference, not a recorded field. Cleaning leaves 1,720, the paper's number.
  - **Glasgow.** All 2,076 files; cleaning leaves 1,635, the paper's number. After cleaning: ages 1, 3, 5, 7, 9, 11, 12, 13, 14, 15, 16 and 17 days; three feeding statuses; 52 collection dates from June 2016 to March 2018.
  - Both counts come out exactly only with the thresholds of the group's later cleaning script ("Bad Blood 1.2": mean absorbance below 600 cm-1 under 0.11; R2 of a polynomial fit to 3900 to 3500 cm-1 under 0.96; absorbance at 1900 cm-1 outside 2.5 interquartile ranges), applied in that order to the two sets together. The notebook the paper cites ("Loco mosquito", thresholds 0.99 and 1.5) leaves 1,549 to 1,575 and 1,639 to 1,682 (table T12).
  - **The match is not complete.** My Glasgow set has 874 young and 761 old spectra. The paper's Table 2 has 895 young and 707 old among the 1,602 left after removing 33, which is impossible with 874 young. So at least 21 spectra differ in label or membership, and I cannot confirm that I have the paper's exact Glasgow set.
- **Where I deviate from the paper's preprocessing.** (a) Features: absorbance at 1,748 wavenumbers, 3996 to 502 cm-1 every 2 cm-1, by linear interpolation; the paper has 1,665 (or 1,666) features and does not give the range. (b) Ifakara files declare 3997 to 502 cm-1 with 1,702 points, but the last value is 0.0000 in all 9,098 files; I assign the 1,701 real points to 3997 to 500 cm-1 (the grid of the Glasgow files measured with the same point count). Using the declared header instead changes nothing material (`data/gridcheck_summary.csv`). (c) Standardisation and PCA (8 components, 98.3% of the variance, whitened) are fitted on the Ifakara source spectra only. (d) Gradient boosting from scikit-learn instead of XGBoost; a 2 x 64 MLP instead of the paper's 6 x 500; no CNN and no t-SNE. (e) "Transfer" here means retraining on the pooled data ("source + k"), the same with the Glasgow spectra up-weighted so that both insectaries carry equal total weight, or training on the Glasgow spectra alone ("k target only"); nothing is fine-tuned. (f) Exact duplicate spectra are removed for all curves (see "How it was checked").

### 2. Check of the pipeline against the paper

**T1. Baseline check (8 PCA scores unless stated; Glasgow = the 1635 files that pass cleaning)**

| quantity | paper (Table 1) | here: mean accuracy [range or central 95% of draws] |
|---|---|---|
| within Ifakara, 5-fold random CV, boosted trees on PCA | 0.90 (XGB-4) | 0.893 [folds 0.872 to 0.922] |
| within Ifakara, 5-fold random CV, MLP on PCA | 0.91 (MLP-1) | 0.913 [folds 0.892 to 0.933] |
| within Ifakara, 5 folds of whole collection dates, boosted trees on PCA | not reported | 0.704 [folds 0.632 to 0.764] |
| within Ifakara, 5-fold random CV, boosted trees on the full spectrum | 0.92 (XGB-1) | 0.913 |
| Ifakara -> Glasgow, no Glasgow spectra | 0.48 (XGB-4), 0.58 (MLP-1), 0.46 (CNN-1) | GB 0.506, MLP 0.491, LR 0.516 |
| + 33 random Glasgow spectra (2%), test on the other 1602 | 0.98 (XGB-6), 0.97 (MLP-3), 1.00 (CNN-2) | GB, source + 33: 0.526 [0.490, 0.557]; GB, 33 target only: 0.590 [0.511, 0.651]; MLP, source + 33: 0.565 [0.504, 0.615]; MLP, 33 target only: 0.597 [0.489, 0.675]; LR, source + 33: 0.512 [0.507, 0.518]; LR, 33 target only: 0.629 [0.562, 0.686] |
| + 82 random Glasgow spectra (5%), test on the other 1553 | 0.97 (XGB-7), 0.96 (MLP-4), 0.96 (CNN-3) | GB, source + 82: 0.562 [0.524, 0.601]; GB, 82 target only: 0.631 [0.563, 0.677]; MLP, source + 82: 0.595 [0.557, 0.626]; MLP, 82 target only: 0.655 [0.611, 0.687]; LR, source + 82: 0.507 [0.499, 0.514]; LR, 82 target only: 0.662 [0.590, 0.691] |

Brackets for the transfer rows are the central 95% of 50 random draws (20 for the MLP). The three within-Ifakara rows that the paper reports agree with it to within 0.01. Without Glasgow spectra all models are near chance here (0.49 to 0.52), as in the paper (0.46 to 0.58). The last two rows do not agree: no model or strategy exceeds 0.65 with 33 Glasgow spectra or 0.71 with 82 (best case: logistic regression on 30 PCA scores of the Glasgow spectra alone). The same holds for the full spectrum without PCA, for each insectary standardised on its own, and for standard normal variate scaling of every spectrum (table T10: 0.46 to 0.68 with 33 or 82 spectra).

A simple bound shows how far apart the numbers are. Models trained on 80% of the Glasgow spectra (about 1,270), with all preprocessing fitted on Glasgow, reach at most 0.84 in 5-fold cross-validation with random folds (0.72 for boosted trees on 8 PCA scores; table T9 below). So 38 times more Glasgow training spectra than the paper's 33 give 0.84 at best with these models. I cannot test the paper's CNN (no deep-learning framework here), but the paper reports the same recovery for XGBoost on 8 PCA scores, the model family that matches the paper in the first row of T1. I did not find the cause of the difference.

### 3. Quantity: accuracy against the number of Glasgow spectra added

Design. Source: the 1,720 Ifakara spectra. Target: the 1,588 distinct Glasgow spectra, split once into a transfer pool (850 spectra, 13 groups) and a held-out test set (738 spectra, 16 groups, 401 young and 337 old) made of whole date-linked groups, so that the two parts share no collection date and no measurement date. For each k, k spectra per age class are drawn at random from the pool, 50 times. At k = 200 the draws overlap heavily (the pool has 472 young and 378 old spectra), so the resampling interval there is narrow by construction.

**T2. Main learning curve: Ifakara -> Glasgow, held-out Glasgow batches (738 test spectra, 16 date-linked groups)**

Cells: mean accuracy [central 95% of resamples] / mean macro-F1. 50 resamples per k.

| k per class | LR, k target only | GB, k target only | GB, source + k | GB, source + k, up-weighted | LR, source + k |
|---|---|---|---|---|---|
| 0 | (no target data) | (no target data) | 0.496 / 0.372 | (no target data) | 0.511 / 0.393 |
| 1 | 0.531 [0.372, 0.622] / 0.504 | 0.543 [0.543, 0.543] / 0.352 | 0.491 [0.476, 0.506] / 0.374 | 0.488 [0.466, 0.512] / 0.385 | 0.511 [0.509, 0.512] / 0.393 |
| 2 | 0.555 [0.425, 0.642] / 0.533 | 0.506 [0.430, 0.593] / 0.483 | 0.491 [0.476, 0.503] / 0.379 | 0.494 [0.461, 0.537] / 0.405 | 0.510 [0.508, 0.512] / 0.393 |
| 5 | 0.561 [0.445, 0.637] / 0.549 | 0.539 [0.440, 0.605] / 0.526 | 0.488 [0.465, 0.510] / 0.389 | 0.503 [0.456, 0.562] / 0.433 | 0.508 [0.503, 0.512] / 0.392 |
| 10 | 0.565 [0.461, 0.629] / 0.555 | 0.543 [0.438, 0.629] / 0.536 | 0.492 [0.461, 0.518] / 0.408 | 0.503 [0.466, 0.543] / 0.450 | 0.504 [0.498, 0.510] / 0.390 |
| 20 | 0.575 [0.448, 0.659] / 0.565 | 0.552 [0.477, 0.623] / 0.543 | 0.494 [0.463, 0.528] / 0.426 | 0.511 [0.466, 0.557] / 0.471 | 0.500 [0.493, 0.506] / 0.390 |
| 50 | 0.598 [0.515, 0.667] / 0.588 | 0.581 [0.525, 0.629] / 0.572 | 0.520 [0.493, 0.550] / 0.480 | 0.540 [0.501, 0.584] / 0.518 | 0.488 [0.480, 0.497] / 0.385 |
| 100 | 0.607 [0.562, 0.657] / 0.596 | 0.599 [0.545, 0.638] / 0.591 | 0.539 [0.509, 0.566] / 0.515 | 0.552 [0.515, 0.587] / 0.538 | 0.482 [0.472, 0.490] / 0.387 |
| 200 | 0.614 [0.584, 0.640] / 0.604 | 0.610 [0.580, 0.639] / 0.605 | 0.553 [0.523, 0.577] / 0.539 | 0.568 [0.537, 0.589] / 0.559 | 0.462 [0.449, 0.478] / 0.400 |
| whole pool (850 spectra) | 0.617 / 0.595 | 0.613 / 0.601 | 0.565 / 0.549 | 0.583 / 0.570 | 0.482 / 0.437 |

- With one spectrum per class the boosted trees cannot split (two samples per leaf at least) and predict one class for every spectrum.
- **Retraining on source + k barely moves.** Boosted trees gain 0.06 at k = 200; logistic regression gets worse. Up-weighting the Glasgow spectra helps boosted trees a little and logistic regression not at all.
- **The Ifakara data do not help.** Training on the k Glasgow spectra alone is at least as good as source + k at every k. At k = 200 the difference on the same held-out spectra is +0.152 [+0.063, +0.240] for logistic regression and +0.057 [+0.026, +0.098] for boosted trees (95% bootstrap interval over the 16 held-out groups, table T11).
- **The level reached is low.** 0.614 and 0.610 at k = 200 (macro-F1 0.604 and 0.605), 0.617 and 0.613 with all 850 pool spectra. Always guessing the larger class would score 0.543.

**T5. Smallest k from which mean accuracy stays within a margin of its value at k = 200**

| setting | model, strategy | accuracy at k=0 | at k=200 | whole pool | k within 0.02 | k within 0.01 |
|---|---|---|---|---|---|---|
| Ifakara -> Glasgow, held-out batches | LR, k target only | 0.511 | 0.614 | 0.617 | 50 | 100 |
| Ifakara -> Glasgow, held-out batches | GB, k target only | 0.496 | 0.610 | 0.613 | 100 | 200 |
| Ifakara -> Glasgow, held-out batches | GB, source + k | 0.496 | 0.553 | 0.565 | 100 | 200 |
| Ifakara -> Glasgow, random split | LR, k target only | 0.524 | 0.682 | 0.702 | 100 | 100 |
| Ifakara -> Glasgow, random split | GB, k target only | 0.514 | 0.697 | 0.706 | 200 | 200 |
| Ifakara -> Glasgow, random split | GB, source + k | 0.514 | 0.656 | 0.673 | 200 | 200 |
| Ifakara -> Glasgow, held-out batches, 30 PCA scores | LR, k target only | 0.490 | 0.622 | 0.626 | 200 | 200 |
| Ifakara -> Glasgow, held-out batches, 30 PCA scores | GB, k target only | 0.482 | 0.574 | 0.560 | 100 | 100 |
| Ifakara -> Glasgow, held-out batches, 30 PCA scores | GB, source + k | 0.482 | 0.556 | 0.564 | 100 | 200 |

Stated margin: 0.02 in accuracy. On held-out batches the curve is within 0.02 of its k = 200 value from **k = 50 per class for logistic regression and k = 100 for gradient boosting** (within 0.01 from 100 and 200). The whole pool adds less than 0.005 to the k = 200 value, so k = 200 is the plateau for these models. Four other partitions of the Glasgow batches give 0.64 to 0.69 (LR) and 0.59 to 0.64 (GB) at k = 200 (table T6). With 30 PCA scores instead of 8 the plateau is 0.62 (LR) and 0.57 (GB).

The uncertainty from having only 16 held-out groups is larger than the resampling intervals:

**T11. Uncertainty from the finite set of held-out batches (Ifakara -> Glasgow, 16 groups; bootstrap over groups)**

| quantity | LR | GB |
|---|---|---|
| accuracy, source only, k=0 | 0.511 [0.379, 0.666] | 0.496 [0.350, 0.654] |
| accuracy, k target only, k=20 | 0.575 [0.476, 0.667] | 0.552 [0.484, 0.620] |
| accuracy, k target only, k=200 | 0.614 [0.484, 0.731] | 0.610 [0.530, 0.701] |
| accuracy, source + k, k=200 | 0.462 [0.334, 0.587] | 0.553 [0.464, 0.648] |
| difference, target only k=200 minus source + k k=0 | +0.104 [-0.020, +0.203] | +0.115 [+0.010, +0.222] |
| difference, target only k=200 minus source + k k=200 | +0.152 [+0.063, +0.240] | +0.057 [+0.026, +0.098] |
| difference, source + k k=200 minus source + k k=0 | -0.049 [-0.135, +0.013] | +0.057 [-0.029, +0.139] |
| difference, target only k=200 minus target only k=20 | +0.039 [-0.001, +0.084] | +0.058 [+0.027, +0.099] |

Per-group accuracy at k=200 (LR, target only) ranges from 0.205 to 0.999 (median 0.728) over the 16 held-out groups.

In the reverse direction (Glasgow as source, all 8,454 cleaned Ifakara laboratory spectra as target, 4,442 held out in 2 date-linked groups) nothing works: 0.51 (GB) and 0.56 (LR) with no Ifakara spectra, and no mean above 0.58 in any setting, the whole pool of 4,012 Ifakara spectra included (table T4).

Figure: `figures/fig1_learning_curves.png`.

### 4. What "unseen" means: same batches or new batches

The paper's protocol draws the 33 spectra at random, so every test spectrum has batch-mates among the candidates for transfer. Repeating the curve with a random test set of the same size (table T3) gives 0.682 (LR) and 0.697 (GB) at k = 200 instead of 0.614 and 0.610: a random split overstates accuracy on new batches of the same insectary by 0.07 to 0.09. The same gap appears inside each insectary on its own:

**T9. Within-insectary 5-fold cross-validation (all preprocessing fitted in the training folds)**

| insectary | features | model | random folds | folds of whole batches |
|---|---|---|---|---|
| Glasgow | PCA8 | LR | 0.688 | 0.617 |
| Glasgow | PCA8 | GB | 0.724 | 0.610 |
| Glasgow | PCA30 | LR | 0.814 | 0.694 |
| Glasgow | PCA30 | GB | 0.840 | 0.638 |
| Glasgow | full spectrum | LR ridge | 0.769 | 0.661 |
| Glasgow | full spectrum | GB | 0.756 | 0.626 |
| Glasgow | SNV+PCA30 | LR | 0.766 | 0.660 |
| Glasgow | SNV+PCA30 | GB | 0.821 | 0.634 |
| Glasgow | SNV+full spectrum | LR ridge | 0.797 | 0.662 |
| Ifakara cohort | PCA8 | LR | 0.796 | 0.754 |
| Ifakara cohort | PCA8 | GB | 0.893 | 0.704 |
| Ifakara cohort | PCA30 | LR | 0.912 | 0.790 |
| Ifakara cohort | PCA30 | GB | 0.936 | 0.742 |
| Ifakara cohort | full spectrum | LR ridge | 0.906 | 0.783 |
| Ifakara cohort | full spectrum | GB | 0.913 | not run |
| Ifakara cohort | SNV+PCA30 | LR | 0.902 | 0.793 |
| Ifakara cohort | SNV+PCA30 | GB | 0.918 | 0.769 |
| Ifakara cohort | SNV+full spectrum | LR ridge | 0.938 | 0.812 |

In the Ifakara cohort each collection date is one age, so "folds of whole batches" there also means ages never seen in training.

### 5. Diversity

Only fields recorded in the file names are used: collection date, age in days, feeding status. For k = 5, 10 and 20 per class, the Glasgow spectra are drawn from one collection date or spread over as many dates as possible, from one age or spread over all ages of the class, from one feeding status or all three (40 resamples each; same pool and held-out test set as above).

**T7. Diversity of the added Glasgow spectra (held-out batches; models trained on the k target spectra only; 40 resamples)**

Cells: difference in mean accuracy [95% bootstrap interval over resamples].

| contrast | model | k=5 | k=10 | k=20 |
|---|---|---|---|---|
| several collection dates minus one date | LR | +0.028 [+0.003, +0.053] | +0.026 [+0.002, +0.051] | +0.032 [+0.010, +0.055] |
| several collection dates minus one date | GB | +0.036 [+0.013, +0.058] | +0.031 [+0.011, +0.051] | +0.013 [-0.006, +0.031] |
| all ages of the class minus one age | LR | +0.036 [+0.014, +0.058] | +0.018 [-0.008, +0.044] | +0.028 [+0.009, +0.046] |
| all ages of the class minus one age | GB | +0.023 [+0.003, +0.043] | +0.022 [-0.000, +0.043] | +0.026 [+0.010, +0.042] |
| all three feeding statuses minus one | LR | -0.002 [-0.025, +0.022] | +0.015 [-0.006, +0.035] | +0.024 [+0.001, +0.047] |
| all three feeding statuses minus one | GB | +0.001 [-0.022, +0.025] | +0.010 [-0.008, +0.027] | +0.016 [-0.004, +0.037] |

For models trained on source + k target spectra the same contrasts lie between -0.003 and +0.006.

- For models trained on the Glasgow spectra alone, several dates beat one date by 0.01 to 0.04 and all ages beat one age by 0.02 to 0.04; most intervals exclude zero. Feeding status shows no clear effect. These gains are small next to the spread between resamples (central 95% from 0.45 to 0.66 for logistic regression at k = 20, table T2).
- For models retrained on source + k the make-up of the added spectra makes no difference, because the added spectra make no difference at these k.
- Diversity of the **source** (table T8): replacing the single Ifakara cohort by a set of the same size and age make-up drawn from all Ifakara cohorts and feeding statuses, or by all 8,454 Ifakara spectra, does not improve accuracy on Glasgow without Glasgow spectra (0.46 to 0.47 against 0.50 to 0.51) and changes it by at most 0.04 at k = 100.

Figure: `figures/fig2_target_diversity.png`.

### 6. What this does and does not answer in the authors' sentence

- *Optimal quantities.* For standard models on these spectra there is no small number of target spectra that restores accuracy. Gains are slow, level off by 50 to 100 spectra per age class, and the level is 0.61 on new batches (0.68 to 0.70 when test spectra share batches with the added ones). The paper's 2% is not supported by this re-analysis. The question for the paper's own method stays open, because its transfer result is not reproduced here.
- *Diversity.* Spreading the added spectra over dates and ages helps a little (0.01 to 0.04). Diversity of the source within one insectary does not help.
- *Generalisability to unseen datasets.* How the test set is drawn matters as much as how many spectra are added: random splits overstate accuracy on new batches by 0.07 to 0.09 here, and by 0.04 to 0.20 inside one insectary (table T9).
- *Not answered.* Whether a CNN fine-tuned on 33 spectra behaves differently; anything about field-caught mosquitoes, other species, other insectaries or finer age classes. The data are two insectaries, one species, laboratory mosquitoes.

## How it was checked

- **Leakage, same spectrum on both sides.** 89 Glasgow files are 42 distinct spectra stored under several names (23 spectra of age 16 appear once as gravid and once as sugar-fed; 18 spectra of age 12 and one of age 5 appear under 2 to 6 mosquito numbers; no duplicate has conflicting ages). One copy of each is kept: 47 of the 1,635 cleaned files are dropped, leaving 1,588. The paper-style check was run with and without the copies (differences of at most 0.03, `data/baseline_summary.csv`).
- **Leakage, same mosquito or same batch on both sides.** The held-out test set is made of whole groups, where a group is a connected set of collection dates and measurement dates (two files are in one group if they share either date, directly or through a chain). A repeat scan of one mosquito carries the same dates and so stays on one side. `verify.py` rebuilds the split and confirms that pool and test share no collection date, no measurement date and no spectrum. An ad-hoc nearest-neighbour search (not in the shipped scripts) found no cluster of near-identical spectra: after removing exact copies, the smallest root-mean-square difference between two spectra is 0.0005 absorbance units in Glasgow and 0.0009 in Ifakara, against a median nearest-neighbour difference of 0.004 in both.
- **The test set is fixed by a rule that sees no model.** Groups are shuffled with seed 20261127; whole groups are added until 45% of the spectra are reached; the first shuffle whose test set holds 40 to 55% of the spectra, with each class between 40 and 60% of it and at least 220 pool spectra per class, is used (the first one qualified).
- **Nothing is fitted or chosen on the test set.** Scaler and PCA are fitted on the source spectra; model settings were fixed before the reported runs and nothing was tuned on accuracy. Two choices were made for compute time only: the MLP was shortened from 500 to 200 epochs before its reported run, and it was left out of the learning curves (it appears in the baseline check only). The side analyses (30 PCA scores, full spectrum, per-insectary standardisation, SNV, source diversity, other partitions) were added after the main results were seen; every variant that was run is reported and none was used to choose the main configuration.
- **Intervals.** Brackets are the central 95% of resamples of the added spectra (50 for the main curve). They do not contain the sampling error of the test set; table T11 gives a bootstrap over the 16 held-out groups, and table T6 four other partitions.
- **`verify.py`** (about 10 seconds, offline, its own code): checks file checksums; recomputes the 67 headline numbers of `result.json` from the per-run tables; rebuilds the split; refits logistic regression and gradient boosting from the cached PCA scores with fresh random draws (source-only accuracy, the paper-style check with 33 spectra, a reduced learning curve at k = 5, 20, 100, 200 with 12 resamples) and compares with the stored values; tests the qualitative claims. It passes, and it fails when a headline number in `result.json` is altered (tested once). With `--data-dir` it also rebuilds the PCA scores from the feature matrix made from the public deposit and finds them identical to the cache.
- **Numerical libraries.** numpy 2.0.2 with Apple's Accelerate raises floating-point warnings inside matrix products on this machine. The products were compared with `numpy.einsum` (largest difference 1e-13, all values finite), and the warnings were then muted.

## What is not done, and known limits

- **The paper's transfer result is not reproduced and I do not know why.** Ruled out as causes on my side, each by a run: duplicates, the number of PCA components (8 or 30), PCA or full spectrum, per-insectary standardisation, SNV scaling, and the wavenumber assignment of the Ifakara files. Not ruled out: a different Glasgow set or different labels in the paper (the class counts differ, section 1), a transfer step that differs from anything described here, or behaviour specific to the CNN. The article gives no link to its analysis code (its only repository link is the cleaning notebook).
- No CNN, no fine-tuning, no t-SNE: scikit-learn only, as instructed. The paper's XGBoost and MLP-on-PCA rows are the fair comparison.
- Model settings are defaults and were not tuned; tuned models may do better. The within-Glasgow figures (0.84 at best with about 1,270 training spectra) make it unlikely that tuning alone closes the gap to 0.97 from 33 spectra, but this is not shown.
- One fixed held-out test set for the main curve; 16 groups, so the group bootstrap is wide. The reverse direction has only 2 held-out groups and no group bootstrap.
- Two insectaries, one species, laboratory-reared mosquitoes, two age classes. Glasgow has no mosquitoes of age 2, 4, 6, 8 or 10 days.
- The Ifakara cohort is identified by an inferred emergence date. The other Ifakara spectra (used for the source-diversity runs and the reverse direction) were cleaned with the fences computed on the paper-like sets, which removes 486 of them at 1900 cm-1.
- Not done from the triage plan: calibration, inverse power-law fits, uncertainty-based choice of the transfer spectra, CORAL.
- **Compute.** About 22 minutes of wall-clock compute at up to 4 worker processes, about 75 CPU-minutes in all (`data/compute_log.txt`). A first run of the baseline script did not pin the numerical libraries to one thread: its main process used about 7 cores beside 4 workers for about 4.5 minutes before I noticed and killed it; its output was discarded. In CPU time the session is over the 25 minutes asked for.

## Prior and related work

- **Siria et al. 2022**, Nature Communications, doi:10.1038/s41467-022-28980-8 (full text read through Europe PMC, PMC8938457). Already reports accuracy against the number of target spectra in another setting: a CNN trained on laboratory mosquitoes of three species and re-calibrated with 0 to 1,452 semi-field mosquitoes (convolutional layers frozen; three age classes and species; 20 models per size). Accuracy passes 0.80 with 324 semi-field spectra and 0.90 with more than 815; without the laboratory data the same numbers of spectra give 0.70 and 0.83. That is a learning curve for quantity at the scale of hundreds, with a benefit from the source data that I do not see here. It does not address diversity of the added spectra or held-out batches in the passages I read. It is the origin of the deposit used here.
- **Works citing the BMC Bioinformatics paper**: 26 in OpenAlex on 2026-11-27, titles and abstracts read. None reports a learning curve for the amount or diversity of transfer data. Closest: doi:10.1038/s41598-026-46306-2 (male *An. gambiae* s.l., XGBoost; age accuracy 0.85 in the laboratory, 0.50 in semi-field, 0.70 after transfer learning; abstract only) and doi:10.1186/s13071-024-06209-5 (*An. funestus*, no transfer; abstract only).
- **Works citing Siria et al.**: 68 in OpenAlex, titles read, abstracts read for those on transfer or generalisation. Relevant to the batch effects seen here: doi:10.1186/s13071-022-05396-3 (preservation method and storage time: models trained on silica-preserved *An. arabiensis* fall from 0.95 to 0.72 and 0.66 on ethanol-preserved and frozen ones; abstract only).
- **Cleaning scripts**: github.com/SimonAB/Gonzalez-Jimenez_MIRS (tag v1.0, "Loco mosquito.ipynb", cited by the paper) and github.com/SimonAB/DL-MIRS_Siria_et_al ("Bad Blood 1.2.ipynb"), both opened and read.
- **Web searches** (four, 2026-11-27; results seen as snippets only): "mid-infrared spectroscopy mosquito age transfer learning number of target samples required learning curve generalisability Anopheles"; "Mwanga 'transfer learning' 'dimensionality reduction' mosquito ages mid-infrared spectra optimal amount of transfer data follow-up study insectaries"; "infrared spectroscopy mosquito age prediction batch effect cohort held-out validation random split overestimates accuracy machine learning generalisation"; "Mwanga 2024 OR 2025 mid-infrared spectroscopy 'transfer learning' wild Anopheles age classification number of samples needed for transfer insectary to field". Nothing found that settles the question, and nothing that reports a failed or successful independent reproduction of the 2% result.

## How to reproduce

```
PY=/path/to/venv/bin/python      # Python 3.9, numpy 2.0.2, scipy 1.13.1, scikit-learn 1.6.1, pandas, matplotlib
OUT=results/mosquito-mir-transfer/431543540616
WORK=/some/scratch/dir

# 1. quick check, offline, about 10 seconds
$PY -I $OUT/verify.py

# 2. the spectra from the public deposit: about 53 MB of downloads, 2 minutes
mkdir -p $WORK/deposit_meta
$PY -I $OUT/code/list_zip.py      $WORK/deposit_meta/central_directory.json
$PY -I $OUT/code/fetch_subset.py  $WORK/deposit_meta/central_directory.json $WORK/raw
$PY -I $OUT/code/build_dataset.py $WORK/deposit_meta/central_directory.json $WORK/raw $WORK/data
$PY -I $OUT/code/make_features.py $WORK/data
$PY -I $OUT/verify.py --data-dir $WORK/data

# 3. all experiments: about 15 minutes with 4 single-threaded workers
cd $OUT/code
$PY exp_baseline.py $WORK/data $WORK/e1_baseline.csv 4 50
for c in I2G_main I2G_randomsplit G2I_main I2G_diversity I2G_altsplits I2G_sourcediv I2G_pc30; do
  $PY exp_curves.py $WORK/data $WORK/runs $c 4
done
$PY exp_diagnostics.py $WORK/data $WORK/diag.csv 4
$PY -I qc_counts.py $WORK/data $WORK/deposit_meta/central_directory.json $OUT/data
$PY -I make_features.py $WORK/data declaredT && $PY exp_gridcheck.py $WORK/data $OUT/data/gridcheck_summary.csv
$PY aggregate.py $WORK $OUT
$PY make_scores_cache.py $WORK/data $OUT/data
$PY -I make_tables_md.py $OUT > $OUT/data/tables.md
$PY make_result_json.py $OUT
```

The working files of this session (feature matrix, raw spectra) were deleted at the end to free disk space; step 2 rebuilds them.

## Draft note to the authors

*Draft only. Not sent. Written by an AI agent; not reviewed by a specialist.*

Dear Dr Mwanga and colleagues, an AI agent re-analysed the *An. arabiensis* laboratory spectra of the Enlighten deposit (doi:10.5525/gla.researchdata.1235) with scikit-learn models. On 8 PCA scores it matches your within-Ifakara accuracy (boosted trees 0.89, MLP 0.91) and the failure on Glasgow (0.49 to 0.52), but not the recovery with 33 or 82 Glasgow spectra: at best 0.65 and 0.71, against 0.96 to 1.00 in your Table 1. Models trained on 80% of the Glasgow spectra reach at most 0.84 with random folds and 0.69 with whole batches held out. Our Glasgow set has 1,635 spectra, as yours, but 874 young and 761 old, which cannot give the 895 and 707 of your Table 2. Could you tell us which Glasgow spectra and labels you used, and how the 2% update was done for XGBoost? Code and tables are available on request.
