# EdgeControl

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25456935.svg)](https://doi.org/10.5281/zenodo.25456935)

EdgeControl is a Python simulator for Edge-based remote control of industrial plants. Control laws are
generated and re-optimized online by genetic programming (GP) on control virtual machines (CVMs) that
may fail. The state of the GP search is saved periodically in checkpoints on storage virtual machines
(SVMs), so that an interrupted optimization resumes from the last checkpoint.

This repository contains the simulator, the test campaign and the results reported in the paper:

> S. Berrani, A. Belgacem, A. Bradai, M. Kihl. *Online Genetic Programming with Checkpoint-Based
> Recovery for Edge-Based Remote Control.* Submitted to the Journal of Systems Architecture.

## Contents

| Folder or file | Content |
|---|---|
| `app/` | The simulator: web interface (Flask), plant models, GP and its enhancements, CVMs and SVMs, fault injection, checkpointing |
| `campaign/` | The 68 acceptance tests and the scripts that produce their results and plots |
| `tests/` | Unit tests and functional tests (pytest) |
| `resultats_tests/` | Results of the full campaign used in the paper: one folder per test, `RAPPORT.md`, `RESULTATS_TESTS.xlsx` |
| `paper/PAPER_TESTS.md` | Link between each test, figure and table of the paper and the campaign |
| `docs/` | Test plan (French) and French version of this file |
| `requirements.txt` | Dependencies; `requirements-lock.txt` gives the exact versions used for the paper |

Most comments, messages and result files are written in French. Folder and test names are used as
they appear in the code.

## Main features

- Plants described by state equations: first-order system, unstable first-order system,
  mass-spring-damper, nonlinear tank, DC motor and inverted pendulum.
- Standard GP for control law design (Koza), with three optional enhancements that can be combined:
  - **M**: tuning of numeric constants by Differential Evolution (DE/rand/1/bin);
  - **R**: selection of genetic operators by an ε-greedy multi-armed bandit;
  - **C**: initialization from a case base of laws of similar plants.
- CVM failures sampled from an exponential or Weibull distribution, with rollback and restart costs.
- Checkpointing with Young's interval or with an analytical completion-time model.
- Exact resumption of an interrupted GP run, including the state of the random number generator.
- Online cycle: detection of a cost increase, re-optimization, stability check, deployment.

## Installation

Requirements: Python 3.10 or later. The paper results were obtained with Python 3.14.7 on Windows 11.

Windows:

```
installer.bat
demarrer.bat
```

Linux or macOS:

```
./installer.sh
./demarrer.sh
```

Then open http://127.0.0.1:5000 and create an account (the first account is the administrator).
The database `instance/edge.db` is created at the first start.

For a deployment outside your own computer, set the environment variable `EDGE_SECRET_KEY` to a
random value.

## Running the tests

Unit and functional tests (106 tests, about 2 minutes):

```
pip install -r requirements-dev.txt
python -m pytest tests
```

Full campaign of 68 tests (about 8 hours on the machine used for the paper):

```
tout_lancer.bat          (Windows)
./tout_lancer.sh         (Linux, macOS)
```

Selected tests:

```
lancer_tests.bat B-01 F-03       (Windows)
./lancer_tests.sh B-01 F-03      (Linux, macOS)
python -m campaign.lancer etat   (status of all tests)
```

Each test writes its results to `resultats_tests/<ID>/`: `summary.md`, `summary.json`, `data.csv` and
plots. Running a test again overwrites its folder. Some tests reuse the results of previous ones
(for example F-01 to F-03 use B-01 to E-04); the full campaign runs them in the right order.

## Reproducing the paper

`paper/PAPER_TESTS.md` lists, for each of the 22 tests of the paper and for each figure and table,
the campaign test that produces the values. The results provided in `resultats_tests/` come from the
run of 19 December 2026 with the `complet` profile.

The same random seed gives the same results on the same platform. A different Python version or
operating system may produce a different GP control law for the same seed.

## How to cite

If you use EdgeControl, please cite the paper above and this software (see `CITATION.cff`, or the
"Cite this repository" button on GitHub).

## License

- Code: MIT License (see `LICENSE`).
- Results in `resultats_tests/` and documents in `docs/`: Creative Commons Attribution 4.0
  International (CC BY 4.0).

## Acknowledgment

Part of the EdgeControl code was developed with the help of Claude, an AI assistant developed by
Anthropic. The authors designed the simulator and reviewed, extended and verified the entire codebase.
