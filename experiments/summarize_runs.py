#!/usr/bin/env python3
"""Aggregate JCLR-CRE run logs into CSV/Markdown tables and optional plots.

Works with Python stdlib only for CSV/Markdown summaries; uses scipy for paired
t-test p-values and matplotlib for figures when installed.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

MIB = 1024.0 * 1024.0
SEED_SUFFIX_RE = re.compile(r"^(?P<tag>.+)_seed(?P<seed>\d+)$")


def _safe_mean_std(vals: list[float]) -> tuple[float, float]:
    n = len(vals)
    if n == 0:
        return (math.nan, math.nan)
    mean = sum(vals) / n
    if n == 1:
        return (mean, 0.0)
    var = sum((x - mean) ** 2 for x in vals) / (n - 1)
    return (mean, math.sqrt(var))


def _paired_ttest(xs: list[float], ys: list[float]) -> tuple[float, float | None]:
    diffs = [a - b for a, b in zip(xs, ys)]
    mean_d, std_d = _safe_mean_std(diffs)
    n = len(diffs)
    if n < 2 or std_d == 0.0:
        return (mean_d, None)
    t_stat = mean_d / (std_d / math.sqrt(n))
    try:
        from scipy import stats  # type: ignore

        _, p_val = stats.ttest_rel(xs, ys)
        return (mean_d, float(p_val))
    except Exception:
        return (mean_d, None)


def _extract_info_mib(memory_bytes: dict[str, Any], replay_mode: str, tag: str) -> float:
    if not memory_bytes:
        return 0.0
    if replay_mode == "none" or tag == "C0":
        return 0.0
    if replay_mode == "independent_marginal" or tag in ("C1", "C2", "C2_ORTH768"):
        key = "independent_marginal_info_bytes"
    elif replay_mode == "independent_diag" or tag == "C7":
        key = "diagonal_info_bytes"
    elif replay_mode == "task_pooled_independent" or tag == "C9":
        key = "task_pooled_info_bytes"
    else:
        key = "information_bearing_bytes"
    val = memory_bytes.get(key)
    if val is None:
        val = memory_bytes.get("information_bearing_bytes") or 0
    return float(val) / MIB


def _parse_run(metrics_path: Path, runs_root: Path) -> dict[str, Any]:
    data = json.loads(metrics_path.read_text(encoding="utf-8"))
    run_dir = metrics_path.parent
    rel = run_dir.relative_to(runs_root)
    group = rel.parts[0] if len(rel.parts) > 1 else "."
    run_name = run_dir.name

    ms = data.get("metrics_summary", {})
    stages = data.get("stages", [])
    last_eval = stages[-1].get("eval_stats", {}) if stages else {}
    proto = last_eval.get("protocol_macros", {})
    mem = data.get("memory_bytes", {})
    seed_manifest = data.get("seed_manifest", {})

    wall_min = None
    peak_alloc_mib = None
    env_path = run_dir / "resource_env.json"
    if env_path.is_file():
        env = json.loads(env_path.read_text(encoding="utf-8"))
        if env.get("wall_time_sec") is not None:
            wall_min = float(env["wall_time_sec"]) / 60.0
        if env.get("peak_memory_allocated_bytes") is not None:
            peak_alloc_mib = float(env["peak_memory_allocated_bytes"]) / MIB

    replay_mode = ""
    cfg_path = run_dir / "resolved_config.yaml"
    if cfg_path.is_file():
        cfg_text = cfg_path.read_text(encoding="utf-8")
        rm = re.search(r"^replay_mode:\s*(\S+)", cfg_text, flags=re.MULTILINE)
        if rm:
            replay_mode = rm.group(1).strip()

    variant = str(data.get("variant", ""))
    m = SEED_SUFFIX_RE.match(run_name)
    tag = m.group("tag") if m else run_name
    seed = int(m.group("seed")) if m else seed_manifest.get("base_seed")
    info_mib = _extract_info_mib(mem, replay_mode, tag)

    return {
        "group": group,
        "run_name": run_name,
        "tag": tag,
        "variant": variant,
        "seed": seed,
        "num_tasks": len(stages),
        "final_clean_pct": float(ms.get("final_macro", math.nan)) * 100.0,
        "final_raw_pct": float(proto.get("wave_compatible_raw", math.nan)) * 100.0,
        "final_ep_clean_pct": float(proto.get("entity_pair_overlap_diagnostic", math.nan)) * 100.0,
        "final_micro_pct": float(ms.get("final_micro", math.nan)) * 100.0,
        "aia_pct": float(ms.get("aia", math.nan)) * 100.0,
        "forgetting_pct": float(ms.get("final_forgetting", math.nan)) * 100.0,
        "route_pct": float(last_eval.get("route_accuracy", math.nan)) * 100.0,
        "oracle_pct": float(last_eval.get("oracle_route_accuracy", math.nan)) * 100.0,
        "oracle_gap_pct": float(last_eval.get("oracle_route_gap", math.nan)) * 100.0,
        "nll": float(last_eval.get("nll", math.nan)),
        "ece": float(last_eval.get("ece", math.nan)),
        "info_mib": info_mib,
        "alloc_mib": float(mem.get("allocated_bytes", 0)) / MIB,
        "wall_min": wall_min,
        "peak_alloc_mib": peak_alloc_mib,
        "macro_curve": [float(x) * 100.0 for x in ms.get("macro_a", [])],
        "route_curve": [float(s.get("eval_stats", {}).get("route_accuracy", math.nan)) * 100.0 for s in stages],
        "oracle_curve": [float(s.get("eval_stats", {}).get("oracle_route_accuracy", math.nan)) * 100.0 for s in stages],
    }


def _write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def _fmt_ms(vals: list[float], suffix: str = "%", digits: int = 2) -> str:
    m, s = _safe_mean_std(vals)
    if math.isnan(m):
        return "—"
    return f"{m:.{digits}f}{suffix} ± {s:.{digits}f}{suffix}"


def _build_multiseed_rows(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in runs:
        if r["num_tasks"] == 10 and ("multiseed" in r["group"] or "ablations" in r["group"]):
            grouped[(r["group"], r["tag"])].append(r)

    summary_rows: list[dict[str, Any]] = []
    for (group, tag), items in sorted(grouped.items()):
        items = sorted(items, key=lambda x: x["seed"] or 0)
        summary_rows.append(
            {
                "group": group,
                "tag": tag,
                "variant": items[0]["variant"],
                "n": len(items),
                "seeds": ",".join(str(x["seed"]) for x in items),
                "t10_clean_mean": round(_safe_mean_std([x["final_clean_pct"] for x in items])[0], 4),
                "t10_clean_std": round(_safe_mean_std([x["final_clean_pct"] for x in items])[1], 4),
                "t10_raw_mean": round(_safe_mean_std([x["final_raw_pct"] for x in items])[0], 4),
                "t10_raw_std": round(_safe_mean_std([x["final_raw_pct"] for x in items])[1], 4),
                "aia_mean": round(_safe_mean_std([x["aia_pct"] for x in items])[0], 4),
                "aia_std": round(_safe_mean_std([x["aia_pct"] for x in items])[1], 4),
                "fgt_mean": round(_safe_mean_std([x["forgetting_pct"] for x in items])[0], 4),
                "fgt_std": round(_safe_mean_std([x["forgetting_pct"] for x in items])[1], 4),
                "route_mean": round(_safe_mean_std([x["route_pct"] for x in items])[0], 4),
                "route_std": round(_safe_mean_std([x["route_pct"] for x in items])[1], 4),
                "oracle_mean": round(_safe_mean_std([x["oracle_pct"] for x in items])[0], 4),
                "oracle_std": round(_safe_mean_std([x["oracle_pct"] for x in items])[1], 4),
                "nll_mean": round(_safe_mean_std([x["nll"] for x in items])[0], 4),
                "ece_mean": round(_safe_mean_std([x["ece"] for x in items])[0], 4),
                "info_mib_mean": round(_safe_mean_std([x["info_mib"] for x in items])[0], 2),
                "_items": items,
            }
        )
    return summary_rows


def _render_markdown(runs: list[dict[str, Any]], ms_rows: list[dict[str, Any]]) -> str:
    lines = [
        "# JCLR-CRE — Automated Run Summary",
        "",
        f"Total indexed runs: **{len(runs)}**",
        "",
        "## 1. Multi-Seed / Ablation Summaries (`10-task`)",
        "",
        "| Group | Tag | n | T10 Clean | T10 Raw | AIA | Fgt@10 | Route@10 | Oracle@10 | InfoMem (MiB) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sr in ms_rows:
        items = sr["_items"]
        lines.append(
            f"| `{sr['group']}` | `{sr['tag']}` | {sr['n']} "
            f"| {_fmt_ms([x['final_clean_pct'] for x in items])} "
            f"| {_fmt_ms([x['final_raw_pct'] for x in items])} "
            f"| {_fmt_ms([x['aia_pct'] for x in items])} "
            f"| {_fmt_ms([x['forgetting_pct'] for x in items])} "
            f"| {_fmt_ms([x['route_pct'] for x in items])} "
            f"| {_fmt_ms([x['oracle_pct'] for x in items])} "
            f"| {sr['info_mib_mean']:.1f} |"
        )

    # Paired comparisons for C4 vs C2 in multiseed groups
    paired_lines = []
    by_group: dict[str, dict[str, dict[int, dict[str, Any]]]] = defaultdict(lambda: defaultdict(dict))
    for sr in ms_rows:
        for item in sr["_items"]:
            if item["seed"] is not None:
                by_group[sr["group"]][sr["tag"]][int(item["seed"])] = item

    for group, tags in sorted(by_group.items()):
        if "C2" in tags and "C4" in tags:
            common = sorted(set(tags["C2"]) & set(tags["C4"]))
            if len(common) >= 2:
                xs = [tags["C4"][s]["final_clean_pct"] for s in common]
                ys = [tags["C2"][s]["final_clean_pct"] for s in common]
                mean_d, p_val = _paired_ttest(xs, ys)
                p_str = f"p={p_val:.4f}" if p_val is not None else "p=N/A (install scipy)"
                paired_lines.append(f"- `{group}` (`C4 − C2`, `n={len(common)}`): `{mean_d:+.3f}%` ({p_str})")

    if paired_lines:
        lines.extend(["", "### Paired Tests", *paired_lines])

    lines.extend(
        [
            "",
            "## 2. All Individual Runs",
            "",
            "| Group | Run | Tasks | T10/Final Clean (%) | AIA (%) | Fgt (%) | Route (%) | Oracle (%) | InfoMem (MiB) |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for r in sorted(runs, key=lambda x: (x["group"], x["run_name"])):
        lines.append(
            f"| `{r['group']}` | `{r['run_name']}` | {r['num_tasks']} "
            f"| {r['final_clean_pct']:.2f} | {r['aia_pct']:.2f} | {r['forgetting_pct']:.2f} "
            f"| {r['route_pct']:.2f} | {r['oracle_pct']:.2f} | {r['info_mib']:.1f} |"
        )
    lines.append("")
    return "\n".join(lines)


def _try_plot(runs: list[dict[str, Any]], ms_rows: list[dict[str, Any]], out_dir: Path) -> list[Path]:
    try:
        import matplotlib.pyplot as plt  # type: ignore
    except Exception:
        return []

    written: list[Path] = []
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # 1. Learning curves for multiseed FewRel & TACRED
    for ds_key, group_name in (("fewrel", "jclr_multiseed_fewrel"), ("tacred", "jclr_multiseed_tacred")):
        subset = [sr for sr in ms_rows if sr["group"] == group_name]
        if not subset:
            continue
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        tasks = list(range(1, 11))
        for sr in subset:
            items = sr["_items"]
            means, stds = [], []
            for ti in range(10):
                vals = [it["macro_curve"][ti] for it in items if len(it["macro_curve"]) == 10]
                m, s = _safe_mean_std(vals)
                means.append(m)
                stds.append(s)
            ax.plot(tasks, means, marker="o", linewidth=2, label=f"{sr['tag']} Macro (n={sr['n']})")
            ax.fill_between(tasks, [m - s for m, s in zip(means, stds)], [m + s for m, s in zip(means, stds)], alpha=0.15)
        ax.set_title(f"{ds_key.upper()} 10-Task Accuracy Curve (5-Seed Mean ± Std)")
        ax.set_xlabel("Task ID")
        ax.set_ylabel("Macro Accuracy (%)")
        ax.set_xticks(tasks)
        ax.grid(alpha=0.3)
        ax.legend()
        fp = fig_dir / f"learning_curve_{ds_key}_5seed.png"
        fig.tight_layout()
        fig.savefig(fp, dpi=180)
        plt.close(fig)
        written.append(fp)

    # 2. Memory–Accuracy Pareto scatter (10-task runs)
    ten_task = [r for r in runs if r["num_tasks"] == 10 and r["final_clean_pct"] > 15.0]
    if ten_task:
        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        for group_name in sorted({r["group"] for r in ten_task}):
            pts = [r for r in ten_task if r["group"] == group_name]
            ax.scatter([p["info_mib"] for p in pts], [p["final_clean_pct"] for p in pts], label=group_name, alpha=0.8)
        ax.set_title("10-Task Info Memory vs. Final Clean Accuracy")
        ax.set_xlabel("Information-Bearing Memory (MiB)")
        ax.set_ylabel("T10 Clean Macro Accuracy (%)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
        fp = fig_dir / "pareto_memory_accuracy.png"
        fig.tight_layout()
        fig.savefig(fp, dpi=180)
        plt.close(fig)
        written.append(fp)

    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize JCLR-CRE runs into CSV/Markdown and optional plots.")
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"), help="Root directory containing run subfolders.")
    parser.add_argument("--out-dir", type=Path, default=Path("runs/summary"), help="Output directory for tables/plots.")
    parser.add_argument("--no-plots", action="store_true", help="Skip matplotlib figure generation.")
    args = parser.parse_args()

    runs_root = args.runs_dir.resolve()
    metrics_files = sorted(runs_root.rglob("metrics.json"))
    if not metrics_files:
        raise SystemExit(f"No metrics.json files found under {runs_root}")

    runs = [_parse_run(p, runs_root) for p in metrics_files]
    ms_rows = _build_multiseed_rows(runs)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    all_fields = [
        "group",
        "run_name",
        "tag",
        "variant",
        "seed",
        "num_tasks",
        "final_clean_pct",
        "final_raw_pct",
        "final_ep_clean_pct",
        "final_micro_pct",
        "aia_pct",
        "forgetting_pct",
        "route_pct",
        "oracle_pct",
        "oracle_gap_pct",
        "nll",
        "ece",
        "info_mib",
        "alloc_mib",
        "wall_min",
        "peak_alloc_mib",
    ]
    _write_csv(args.out_dir / "summary_all_runs.csv", runs, all_fields)

    ms_fields = [
        "group",
        "tag",
        "variant",
        "n",
        "seeds",
        "t10_clean_mean",
        "t10_clean_std",
        "t10_raw_mean",
        "t10_raw_std",
        "aia_mean",
        "aia_std",
        "fgt_mean",
        "fgt_std",
        "route_mean",
        "route_std",
        "oracle_mean",
        "oracle_std",
        "nll_mean",
        "ece_mean",
        "info_mib_mean",
    ]
    _write_csv(args.out_dir / "summary_multiseed.csv", ms_rows, ms_fields)

    md_text = _render_markdown(runs, ms_rows)
    md_path = args.out_dir / "summary_report.md"
    md_path.write_text(md_text, encoding="utf-8")

    figs = [] if args.no_plots else _try_plot(runs, ms_rows, args.out_dir)
    print(f"Indexed {len(runs)} runs -> {md_path}")
    print(f"CSV outputs -> {args.out_dir / 'summary_all_runs.csv'}, {args.out_dir / 'summary_multiseed.csv'}")
    if args.no_plots:
        print("Plots: skipped (--no-plots)")
    elif figs:
        print("Plots written:", ", ".join(str(p) for p in figs))
    else:
        print("Plots: skipped (matplotlib not installed)")


if __name__ == "__main__":
    main()
