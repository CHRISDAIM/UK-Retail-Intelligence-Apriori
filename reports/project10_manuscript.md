# Computational scalability and support sensitivity of frequent itemset mining in historical UK online retail
## Abstract
We compared Eclat, low-memory Apriori and FP-Growth across 60 configurations of chronological basket prefixes, support thresholds and maximum itemset lengths, with five repetitions per algorithm (900 runs). All configurations produced matching canonical itemset/support digests. Eclat had the lowest median runtime in 50 configurations, Apriori in ten. Median paired configuration speed ratios (Apriori/Eclat and FP-Growth/Eclat) were 2.886 and 4.371. The same-code runtime replication retained Eclat’s lead in 49 cells. Eclat had the lowest sampled RSS increase and Python-traced peak in all 60 cells under the corrected protocol. Memray ranked Eclat first in four and Apriori first in four of eight shared configurations, reversing the ranking at 5% support. Results concern these implementations and one historical retailer.
## Introduction and related work
Frequent itemsets underpin association-rule discovery. Apriori exploits downward closure; FP-Growth compresses transactions into a prefix tree; Eclat intersects vertical transaction identifier sets. These contrasting representations motivate an empirical comparison rather than a universal complexity ranking.
## Methods
UCI Online Retail (Chen, 2015), CC BY 4.0, contains 541,909 rows. Existing cleaning removed cancellations, nonpositive quantity/price and non-UK transactions, retaining 485,123 rows, 18,019 invoices and 3,916 stock codes. Invoices were deduplicated by stock code and ordered by earliest timestamp and invoice identifier. Prefixes 50/60/70/100%, support 0.5/1/2/3/5%, maximum lengths 2/3/4; integer support threshold ceiling(n*s). Five repetitions in randomized algorithm order per cell, Linux subprocesses, 120-second timeout. Timing includes algorithm-specific representation construction, excludes workbook loading and digest serialization. Apriori and FP-Growth use mlxtend; Eclat uses Python sets. Canonical sorted itemsets and integer counts were hashed with SHA-256. Compare medians within configurations and summarize paired ratios descriptively; overlapping prefixes and repeated thresholds are not independent samples, so no population-level significance test is claimed.
For the corrected memory benchmark, sampled RSS increase was the maximum sampled current RSS minus the subprocess’s own pre-mining RSS (nominal 2 ms sampling, with initial/final observations). In separate subprocess runs, tracemalloc measured peak Python-traced allocation over the mining call. The 60 settings each had three repeats per algorithm per endpoint; report medians and quartiles. The separately instrumented Memray run used native traces and Python allocator tracing for one observation per algorithm across eight cells (50% or 100% prefix, 0.5% or 5% support, length 2 or 4) in fixed Eclat–Apriori–FP-Growth order within one process. These endpoints measure different quantities and cannot be combined. A 32 MiB allocation control was exercised in each instrument.

## Results
All 60 cells and 900 runs present; 180 CSV rows reconciled against JSON medians, counts and RSS. Each cell has five repetitions per algorithm and matching digests/counts. Itemset counts range 33–23,974.
| Algorithm | Min median (s) | Median of medians (s) | Max median (s) | Median within-cell IQR (s) | Wins |
|---|---:|---:|---:|---:|---:|
| Eclat | 0.049 | 0.298 | 6.263 | 0.0036 | 50 |
| Apriori | 0.719 | 0.856 | 5.793 | 0.0125 | 10 |
| FP-Growth | 0.783 | 1.318 | 7.883 | 0.0170 | 0 |
Paired configuration ratios Apriori/Eclat median 2.886 (Q1 1.123, Q3 6.373); FP-Growth/Eclat 4.371 (1.808, 7.899). At 0.5% support Apriori wins 7/12; at 1% it wins 3/12; Eclat wins all 36 cells at support >=2%. These quartiles describe configuration heterogeneity, not confidence intervals.
## Runtime replication and memory audit
The two runtime archives contain 900 runs each; the corrected RSS and Python archives total 1,080 measurements, and Memray adds 24. All 2,904 records agree with the original itemset-count/digest pair for their configuration, on the same workbook hash. This verifies consistency, not correctness against an independent oracle. Runtime CSV medians/counts and memory CSV medians/quartiles were reconstructed from record-level data.

Eclat was fastest on 49/60 replication cells, Apriori on 11/60, with agreement on 59/60 winners between runs. At 70% prefix, 1% support and length two, the winner shifted from Eclat to Apriori. The runners used different Linux hosts, so differences in absolute times are not attributed to the algorithms alone.

| Endpoint | Cells | Eclat lowest | Apriori lowest | FP-Growth lowest |
|---|---:|---:|---:|---:|
| Sampled RSS increase | 60 | 60 | 0 | 0 |
| Python-traced peak | 60 | 60 | 0 | 0 |
| Memray-tracked peak | 8 | 4 | 4 | 0 |

The original lifetime RSS readout tied in every cell, as did medians from the same-code replication. Neither can rank memory. The corrected RSS runs had 4–2,076 samples (median 150) with no zero deltas; a brief peak between samples can still be missed. All three instruments recovered the 32 MiB allocation control. Memray ranked Eclat lowest at 0.5% support and Apriori lowest at 5% in all four settings at each threshold. For the full dataset at 5% support and length four, Eclat had a lower sampled RSS increase (28.88 vs 112.67 MiB) and Python-traced peak (28.17 vs 63.69 MiB), whereas Apriori had the lower Memray-tracked peak (22.17 vs 28.17 MiB). These are observed rankings, not a claim that one profiler is correct and another is wrong.

![Three-panel plot of memory footprints by metric and configuration](project10_memory_endpoints.png)

**Figure 1.** Three peak memory endpoints on the eight overlapping settings, in MiB. RSS and Python are medians of three; Memray is one observation per algorithm. The original archived RSS chart is diagnostic only. The separate corrected archive’s RSS and Python figures show L2 only; the table above covers lengths two through four.

![Paired Apriori-to-Eclat median runtime ratios across the two runtime trials](project10_runtime_replication.png)

**Figure 2.** Paired ratios for all 60 cells. Ratios above one favour Eclat; the diagonal indicates identical ratios across runners.

## Discussion
Eclat's advantage at higher support is consistent with pruning reducing intersection work, but this mechanism was not isolated experimentally. Apriori can be faster at low support. Implementation language, sparse encoding, machine load and catalogue structure confound algorithm-level interpretation. No predictive recommendation accuracy, causal uplift, or cross-country inference follows.
## Limitations and reproducibility
One historical retailer and overlapping prefixes. The same-code runtime reproduction used another runner but is not independent validation on another dataset or implementation. Memory rankings can depend on allocator behaviour, measurement window, and runner environment. Fixed Memray order and one run per algorithm limit reproducibility and do not support significance tests. Reproduce with pip install -r requirements.txt; python -m pytest tests/test_project10.py -q; python -m src.project10. Evidence: [original runtime](https://github.com/CHRISDAIM/UK-Retail-Intelligence-Apriori/actions/runs/45835398377/artifacts/15127299313), [runtime replication](https://github.com/CHRISDAIM/UK-Retail-Intelligence-Apriori/actions/runs/45844550672/artifacts/15134060582), [corrected memory](https://github.com/CHRISDAIM/UK-Retail-Intelligence-Apriori/actions/runs/45844551239/artifacts/15134389342), and [Memray](https://github.com/CHRISDAIM/UK-Retail-Intelligence-Apriori/actions/runs/45844550710/artifacts/15132056604). The original runtime used commit b2b740505723822cea6a49d88f3140330ac48f01; the remaining evidence used commit 87c9f32718b04a0b19a0bd35bdd5367aaac2ab27. See [audit results](project10_archive_audit.json). Source SHA256 43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d. No raw customer identifiers published. No funding or conflict declarations verified; author to confirm before submission.
## Conclusion
Runtime and output agreement reproduced across benchmark archives. Eclat led both corrected memory measures here, but Memray revealed support-dependent rankings on the subset. Choose an implementation and profiler based on the operational resource constraint, and benchmark on the intended workload. This is a manuscript draft, not a submitted or peer-reviewed paper.
## References
Chen, D. (2015). Online Retail. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.
Agrawal, R., & Srikant, R. (1994). Fast algorithms for mining association rules in large databases. *VLDB*, 487–499. https://www.vldb.org/dblp/db/conf/vldb/vldb94-487.html.
Han, J., Pei, J., & Yin, Y. (2000). Mining frequent patterns without candidate generation. *SIGMOD 2000 Proceedings*, 1–12. https://doi.org/10.1145/342009.335372.
Zaki, M. J. (2000). Scalable algorithms for association mining. IEEE Transactions on Knowledge and Data Engineering, 12(3), 372–390. https://doi.org/10.1109/69.846291.

