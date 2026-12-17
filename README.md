# JCLR-CRE

**Joint Conditional Latent Replay and Balanced Relation-Level Routing for Rehearsal-Free Continual Relation Extraction (`M_raw = 0`, 100% Frozen `bert-base-uncased`)**

This repository contains the standalone implementation, unit/integration tests, Colab notebooks, configs, documentation, and verified 10-task experimental logs for **JCLR-CRE** (Track B benchmark: FewRel `10×8 = 80` relations and TACRED `10×4 = 40` positive relations).

---

## 1. Main 5-Seed Results (`[2121, 2221, 2321, 2421, 2521]`)

All runs enforce strict zero raw-text replay (`M_raw = 0`), 100% frozen `bert-base-uncased` + entity markers (`[E1]..[/E1]`, `[E2]..[/E2]`, `max_seq_len = 256`), and full N-way Class-Incremental evaluation with no Task ID at inference.

| Dataset | Variant | T10 Clean (%) | T10 Raw (%) | AIA (%) | Fgt@10 (%) | Route@10 (%) | Oracle@10 (%) | InfoMem |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **FewRel (`10×8`)** | `JCLR-C2` (`indep`, `pq=1536, pz=256`) | `84.40 ± 0.15` | `84.39 ± 0.14` | **`90.39 ± 0.72`** | `7.71 ± 0.27` | `85.78 ± 0.33` | **`96.77 ± 0.47`** | **`370.8 MiB`** |
| **FewRel (`10×8`)** | `JCLR-C4` (`paired`, `pq=1536, pz=256`) | **`84.44 ± 0.08`** | **`84.44 ± 0.08`** | `90.35 ± 0.74` | **`7.71 ± 0.20`** | **`85.90 ± 0.29`** | `96.73 ± 0.45` | `490.8 MiB` |
| **FewRel (`10×8`)** | *WAVE-CRE (AAAI 2025, lit.)* | — | *`~78.7`* | — | — | — | — | — |
| **FewRel (`10×8`)** | *WAVE++ (Neurocomputing 2026, lit.)* | — | *`~82.5`* | — | — | — | — | — |
| **TACRED (`10×4`)** | `JCLR-C2` (`indep`, `pq=1536, pz=256`) | `75.87 ± 0.69` | `75.90 ± 0.67` | `85.13 ± 1.04` | `10.28 ± 0.62` | **`77.91 ± 0.54`** | `95.57 ± 1.32` | **`185.4 MiB`** |
| **TACRED (`10×4`)** | `JCLR-C4` (`paired`, `pq=1536, pz=256`) | **`75.98 ± 0.40`** | **`76.00 ± 0.39`** | **`85.20 ± 1.16`** | **`10.15 ± 0.51`** | `77.86 ± 0.48` | **`95.95 ± 1.11`** | `245.4 MiB` |

- **Empirical Takeaway:** Across 5 locked seeds on both datasets, paired conditional replay (`C4`) shows no statistically significant accuracy advantage over matched independent marginal replay (`C2`) (`p = 0.52` FewRel, `p = 0.74` TACRED), while `C2` saves `24.5%` statistical memory. The primary driver (`+38%–40%` over low-dim unbalanced baselines) is **unbiased/full-query representation (`pq=1536` or `768`, `pz=256 orth`) + relation-level LogSumExp routing + 1:1 class-balanced regularized MLP router (`dropout=0.3`, cosine LR, label smoothing `0.05`)**.

---

## 2. Repository Structure

- `src/jclr_cre/`: Standalone implementation (statistical memory bank, coherent shrinkage + Schur conditional sampler, coupled CE+JS alignment loss, frozen query encoder, trainer, and metrics).
- `experiments/`: CLI runner (`run_jclr_cre.py`) and experiment registry (`jclr_registry.yaml`).
- `configs/track_b/`: Track B YAML configs (`C0–C9` controls + optimal `IDQ1536` / `ORTH768` configs).
- `notebooks/`: Google Colab GPU notebooks from Phase 1 smoke tests through Phase 4 5-seed benchmarks.
- `runs/`: Saved per-seed `metrics.json`, `resolved_config.yaml`, and `resource_env.json` across all experimental phases.
- `tests/`: Offline CPU unit and synthetic integration suite (`U01–U19`, `I01`).
- `docs/`: Full design, protocol, leakage audit, mechanism report, publication tables, and [TODO_MISSING.md](./docs/TODO_MISSING.md).
- `datasets/`: FewRel marked dataset + label vocabularies (see [datasets/README.md](./datasets/README.md) for TACRED placement).

---

## 3. Quickstart

### Run Offline CPU Tests
```bash
pytest -v
```

### Run a Track B Experiment (Colab / CUDA GPU)
```bash
# FewRel 10-task (C2 optimal configuration, seed 2121)
python experiments/run_jclr_cre.py \
  --config configs/track_b/jclr_c2_fewrel_10task_idq1536_opt.yaml \
  --seed 2121 \
  --output-dir runs/custom_fewrel_c2_seed2121

# TACRED 10-task (requires licensed datasets/data_with_marker_tacred.json)
python experiments/run_jclr_cre.py \
  --config configs/track_b/jclr_c2_tacred_10task_idq1536_opt.yaml \
  --seed 2121 \
  --output-dir runs/custom_tacred_c2_seed2121
```

See [docs/JCLR_PAPER_TABLES.md](./docs/JCLR_PAPER_TABLES.md) for publication-ready Markdown/LaTeX tables and [docs/TODO_MISSING.md](./docs/TODO_MISSING.md) for remaining paper-readiness items.
