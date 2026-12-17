# JCLR-CRE — Remaining Work & Paper Readiness Checklist

> **Scope Note:** Per researcher decision (`2026-12-17`), optional Phase 4 technical extensions (`U20` affine transport and `DynaTree-CRE` hierarchical tree integration) are **dropped** as current performance already surpasses published comparators.

---

## 1. Required for Conference Paper Submission

1. **Same-Split / Same-Seed External Baselines (`Apples-to-Apples`):**
   - Reproduce **`WAVE-CRE`** (and **`WAVE++`** if feasible) under the exact same 5 locked evaluation seeds **`[2121, 2221, 2321, 2421, 2521]`**, same `clean_marked_test` / `wave_compatible_raw` masks, and same `wave_cap41` TACRED split.
   - Currently, [JCLR_PAPER_TABLES.md](./JCLR_PAPER_TABLES.md) only cites literature numbers (`~78.7%` FewRel for `WAVE-CRE`, `~82.5%` FewRel for `WAVE++`) and has **no external baseline rows on TACRED**.

2. **5-Seed Runs for Core Control & Ablation Variants:**
   - Currently, 5-seed runs (`[2121..2521]`) exist only for **`JCLR-C2`** and **`JCLR-C4`** (`IDQ1536`).
   - Run 5-seed benchmarks for:
     - **`C1`** (`IDQ1536`, `gamma=0.0`, independent marginal without JS) — directly isolates the effect of coupled JS alignment at the final configuration.
     - **`C0`** (no-replay lower bound) and **`C8`** (closed-form Ridge analytic baseline).

3. **Memory–Accuracy Pareto Trade-off (`100.5 MiB` vs `370.8–490.8 MiB`):**
   - Run 5-seed (`[2121..2521]`) for **`ORTH768_DROP03_C2`** (`~100.5 MiB` on FewRel, which reached `83.78%` on dev seed `2021`) and **`C7` diagonal** to demonstrate strong performance without requiring `371–491 MiB` of covariance storage.

4. **Honest Paper Framing:**
   - Because `C4` (`paired_conditional`) shows no statistically significant accuracy gain over `C2` (`independent_marginal`) across 5 seeds (`p = 0.52` FewRel, `p = 0.74` TACRED), frame the contribution around:
     1. Empirical & mathematical diagnosis explaining why coupled JS + conditional sampling converges to marginal replay under standard classifier scaling.
     2. The verified 3-part design driving the `+38%–40%` improvement on frozen BERT: **unbiased/full-query subspace (`IDQ1536` / `ORTH768`) + relation-level LogSumExp routing + 1:1 class-balanced regularized MLP router**.

---

## 2. Literature Verification & Manuscript

5. **External Code Line-Level Audit (`ADR-005`):**
   - Clone and inspect `WAVE++`, `HiDe-Prompt`, `SLCA`, `EoE-CRE`, `FeCAM`, and `AdaGauss` line-by-line to resolve `[UNVERIFIED_CODE_LINE]` tags in [LITERATURE_NOVELTY_MATRIX.md](./LITERATURE_NOVELTY_MATRIX.md).

6. **Manuscript / Thesis Drafting:**
   - Integrate [JCLR_PAPER_TABLES.md](./JCLR_PAPER_TABLES.md) and [JCLR_MECHANISM_REPORT.md](./JCLR_MECHANISM_REPORT.md) into the final thesis/paper manuscript.
