# Paper tests and campaign tests

The paper (Section 5) reports 22 tests organized around six research questions (RQ1 to RQ6).
They come from the campaign of 68 acceptance tests in `campaign/`. The values of each campaign test
are in `resultats_tests/<ID>/` (`summary.md`, `summary.json`, `data.csv` and plots).
Durations were measured on the machine described in the paper (Intel Core i7-1255U, Windows 11).

## Tests

| Paper | RQ | Subject | Campaign test(s) | Duration |
|---|---|---|---|---|
| Test 1 | RQ1 | Control law generation | AR-01, GP-01, A-01 | < 1 min |
| Test 2 | RQ1 | Comparison with PID controllers | AR-02, GP-01 | < 1 min |
| Test 3 | RQ1 | Measurement noise (10 %) | AR-04, GP-04 | < 1 min |
| Test 4 | RQ1 | Disturbance rejection | AR-03, GP-05 | < 1 min |
| Test 5 | RQ2 | Execution with and without checkpointing | AR-05, CK-02 | < 1 min |
| Test 6 | RQ2 | Effect of the failure rate (including Weibull failures) | AR-06, CK-03, CK-08 | < 1 min |
| Test 7 | RQ2 | Effect of the checkpoint cost | AR-07, CK-04 | < 1 min |
| Test 8 | RQ2 | Effect of rollback reliability | AR-08, CK-05 | < 1 min |
| Test 9 | RQ3 | Exactness of GP recovery | GC-03 | 9 min |
| Test 10 | RQ3 | Cost of checkpointing without failures | GC-01, GC-02 | 2 min |
| Test 11 | RQ3 | GP optimization under failures | GC-06 (and GC-04) | 102 min (+13 min) |
| Test 12 | RQ4 | Complete online cycle and trigger | D-04, D-05 | 4 min |
| Test 13 | RQ4 | Re-optimization under failures | GC-11 | 7 min |
| Test 14 | RQ4 | Effect on the control of the plant | GC-10 | 1 min |
| Test 15 | RQ5 | Quality and reliability of the laws | B-01, B-03 | 3 min |
| Test 16 | RQ5 | Search at an equal budget | B-02 | 8 min |
| Test 17 | RQ5 | Robustness and stability | C-01, C-05 | < 1 min |
| Test 18 | RQ5 | Online cycle and checkpointing per configuration | E-01, D-04, E-04 | 62 min |
| Test 19 | RQ5 | Distance between the stored cases and the plant | D-02 | 8 min |
| Test 20 | RQ6 | Computational cost | F-01 | < 1 min |
| Test 21 | RQ6 | Statistical comparison with standard GP | F-02 | < 1 min |
| Test 22 | RQ6 | Multicriteria selection | F-03 | < 1 min |

Tests B-01 to F-03 use the case base built by A-03. Tests B-03 and F-01 to F-03 reuse the results of
earlier tests and do not run new simulations.

The AR tests check that the simulator reproduces the values of an earlier version of the paper; the
table and figure numbers in their titles refer to that version.

## Figures and tables

| Paper | Campaign test |
|---|---|
| Table 5 (nominal performance) | AR-02, GP-01 |
| Figure 4 (measurement noise) | AR-04, GP-04 |
| Table 6 (disturbance) | AR-03, GP-05 |
| Figure 5 (failure rate) | AR-06 |
| Figure 6 (checkpoint cost) | AR-07 |
| Figure 7 (rollback reliability) | AR-08 |
| Table 7 (exactness of recovery) | GC-03 |
| Table 8 (GP without failures) | GC-02 |
| Figure 8 (GP under failures) | GC-06 |
| Figure 9 (online cycle) | D-04 |
| Figure 10 (re-optimization under failures) | GC-11 |
| Figure 11 (extra tracking error) | GC-10 |
| Figure 12 (quality and reliability) | B-01, B-03 |
| Figure 13 (equal budget) | B-02 |
| Figure 14 (robustness and stability) | C-01, C-05 |
| Figure 15 (online cycle per configuration) | D-04, E-04 |
| Table 9 (distance to the cases) | D-02 |
| Figure 16 (computational cost) | F-01 |
| Table 10 (statistical comparison) | F-02 |
| Table 11 (multicriteria score) | F-03 |

The other campaign tests (GP-02, GP-03, GP-06 to GP-10, CK-01, CK-06, CK-07, CK-09 to CK-11, GC-05,
GC-07 to GC-09, AR-09, A-02, B-04 to B-06, C-02 to C-04, C-06, D-01, D-03, E-02, E-03) are
complementary tests that are not reported in the paper.
