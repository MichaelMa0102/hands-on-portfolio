[← Jinchao Ma’s project portfolio](../../README.md#odorprinter)

# OdorPrinter · What happens when the error limit changes?

*Computational study · 13 December 2026*  
[Run it locally](#reproduce-the-comparison) · [Source selection](replay_selection.py) · [Held-out evaluation](benchmark.py) · [Results CSV](thresholds.csv)

I wanted to know whether a dispenser with a fixed number of channels could cover more target compositions by using premixed ingredients. I compared two inventories with **203 channels each**. One contains premixes. The other contains only the main compound from each corresponding premix.

At the original error limit, the same 736 profiles passed with either inventory. That tie hides a large difference in average error. Across all 976 targets, mean total variation was **0.2639 for premixes** and **0.1517 for single compounds**. Lower is better.

![Pass counts for both inventories from 1% to 40% TV. Premixes rise from 163 to 736 at the 19% to 20% step.](sensitivity.svg)

| Maximum TV | Premix passes | Single-compound passes | Passed with both |
| ---: | ---: | ---: | ---: |
| 10% | 4 | 642 | 4 |
| 15% | 21 | 703 | 21 |
| 19% | 163 | 731 | 161 |
| 20% | 736 | 736 | 736 |
| 21% | 745 | 743 | 743 |
| 25% | 765 | 759 | 759 |
| 30% | 783 | 782 | 782 |

The sweep varies the scoring cutoff while keeping the sources and the target set fixed. It is a sensitivity analysis on the original holdout. An independent replication would need new data.

## What does a match mean?

The input is a **known list of relative chemical proportions**. For each target, the program can adjust how much it draws from each source. It cannot change the contents of any source. The calculation assumes ideal linear mixing.

Let $p$ be the target, $S$ the matrix of fixed source compositions and $x$ the fractions drawn. Every column of $S$ and each target sums to one. The best attainable error is

$$
\min_{x \geq 0,\; \sum_j x_j = 1} \mathrm{TV}(p,Sx)
= \min_{x \geq 0,\; \sum_j x_j = 1} \frac{1}{2}\sum_i |p_i-(Sx)_i|.
$$

Equivalently, TV is one minus the sum of the component-wise overlaps. For example, 70% A and 30% B overlap with 80% A and 20% B by 90%, so the error is 10%. Each target counts once in the mean.

## How the data were split

The [KFO-Atlas v2 workbook](https://zenodo.org/records/22291472) contains 2,282 food aroma profiles. Six had mixed or unusable unit markers. Three whole food categories were set aside before designing the sources. Seven other records shared a paper DOI with the held-out set and were removed from training. That left **1,293 training profiles** and **976 test profiles**.

| Held-out category | Targets | Passed with both inventories at TV ≤ 0.20 |
| --- | ---: | ---: |
| Alcoholic beverages | 540 | 454 |
| Coffee, cocoa, tea and infusions | 236 | 152 |
| Fruit and fruit products | 200 | 130 |
| **Total** | **976** | **736** |

This tests transfer to different food categories. Profiles from the same paper can still be related within a partition. Results are descriptive counts for this collection.

## Why 203 sources?

1. **Choose main ingredients.** Normalize the reported proportions within each training profile. Rank the 659 observed compounds by increasing total share across profiles, breaking ties by peak share and identifier. Try omitting each compound as a main ingredient. Keep it if omitting it would push any profile over the cumulative omission limit.
2. **Assign secondary ingredients.** Each stock has 80% of its main compound and 20% of other compounds. Training recipes draw in proportion to the retained main ingredients. A linear program assigns secondary ingredients across stocks to meet the final TV requirement. The code fills remaining space using reported co-occurrences where available.
3. **Verify the training fit.** A 32.5% omission limit produced 200 main ingredients. The secondary allocation problem was infeasible under these constraints and prescribed recipes. Tightening the cap to 32% produced 203. For example, undecanal alone accounts for 32.11% of the reported fish oil profile #605. The tighter cap required keeping it.

All 1,293 training profiles met the final TV limit of 0.20. The first feasible design used **203 premixes containing 303 distinct compounds**. A smaller inventory may be possible. The 32% cap is a selection rule. The 20% TV limit applies after mixing.

## Why the count jumps at 20%

Suppose the selected main compounds account for a fraction $r$ of a target. For single compounds, the least achievable TV is $1-r$. If $r$ is at least 0.80, draw the premixes in proportion to those target shares. Their main ingredients alone then supply $0.8 p_i/r$ on each retained coordinate. This is at most $p_i$, so those contributions guarantee at least 80% overlap.

**Every target that passes with single compounds at 20% must therefore pass with these premixes at 20%.** Premixes could add more passes. On this split they added none at that particular cutoff.

Of the 573 additional premix passes when moving from 19% to 20%, 298 have minimum TV exactly equal to 20%. The other 275 lie strictly between the cutoffs. The choice of 80% purity makes the 20% boundary especially informative when interpreting this result.

## Reproduce the comparison

Use Python 3.12 in an isolated environment. Download [the original 2,282-profile workbook](https://zenodo.org/records/22291472/files/1_KFO-Atlas_2282_aroma_profiles.xlsx?download=1) into this directory. Keep the spreadsheet unchanged. The loader checks the published file checksum. Run the following commands from `research-materials/odorprinter`.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python benchmark.py 1_KFO-Atlas_2282_aroma_profiles.xlsx --check
```

The message about infeasibility on the first 200-source attempt is expected. The next attempt should recover 203 sources and finish with `All 40 rows match the published counts.`

- To inspect each stock, run `python replay_selection.py 1_KFO-Atlas_2282_aroma_profiles.xlsx --list-stocks`.
- To write a fresh results table, add `--out my_results.csv` to the benchmark command. Choose a new filename.
- [Six small tests](test_benchmark.py) run without downloading the workbook.

<details>
<summary>How the code decides close cases</summary>

For a held-out target, [the scoring code](benchmark.py) maximizes overlap using a linear program. It converts the resulting recipe to normalized, nonnegative rational weights and checks its actual TV. This gives an upper bound on the minimum error.

For a lower bound, the solver suggests a vector $v$ with entries clipped to the interval from zero to one. For any such vector, $v^T p - \max_j v^T S_j$ is a lower bound on TV for every mixture of the stocks. The program evaluates both bounds with exact fractions, including a proportional recipe when applicable.

A profile passes if the upper bound is at or below the cutoff. It fails if the lower bound is above it. An unresolved comparison stops the run. Rounding displayed errors before counting would change the results.

</details>

## What remains open

The model treats reported proportions as the goal. Outlet chemistry, delivery dynamics and human perception need their own experiments. I would like to compare recipes that have similar TV errors but differ in which trace compounds they omit. [Suggestions for a blinded comparison are welcome.](https://github.com/MichaelMa0102/hands-on-portfolio/issues/new)

**Contributions.** I developed the project concept and overall design and reviewed the original calculations and results. Codex helped with feasibility research, implementation and analysis, and prepared this standalone reproduction, verification tests and figure. The comparison uses public data and runs independently of the hardware.

**Data credit.** Jingzhi Zhang and Dachuan Zhang, [KFO-Atlas — A molecular atlas of key food odorants, v2](https://doi.org/10.5281/zenodo.22291472), Zenodo (2026), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The analysis filters and normalizes the reported profiles. The table and plot report derived aggregate results. Download the workbook from the authors.
