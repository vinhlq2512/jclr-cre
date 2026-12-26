#!/usr/bin/env python3
"""Generate publication-quality vector PDF figures for the HUST thesis using TikZ/PGFPlots + Tectonic."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = Path(__file__).resolve().parent
SEEDS = [2121, 2221, 2321, 2421, 2521]

PREAMBLE = r"""\documentclass[tikz,border=4pt]{standalone}
\usepackage{fontspec}
\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{\IfFontExistsTF{TeX Gyre Termes}{\setmainfont{TeX Gyre Termes}}{\setmainfont{Liberation Serif}}}
\usepackage{amsmath,amssymb}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usetikzlibrary{arrows.meta,positioning,fit,backgrounds,calc,shapes.geometric}
% Okabe-Ito colorblind-safe palette
\definecolor{oiBlue}{RGB}{0,114,178}
\definecolor{oiOrange}{RGB}{213,94,0}
\definecolor{oiGreen}{RGB}{0,158,115}
\definecolor{oiPurple}{RGB}{120,94,160}
\definecolor{oiSky}{RGB}{86,180,233}
\definecolor{oiGray}{RGB}{95,95,95}
\definecolor{bgBlue}{RGB}{236,244,250}
\definecolor{bgGreen}{RGB}{235,247,242}
\definecolor{bgOrange}{RGB}{253,242,233}
\definecolor{bgGray}{RGB}{245,245,247}
"""


def _load_curves(folder: Path, variant: str) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    macro_list, route_list, oracle_list = [], [], []
    for s in SEEDS:
        m = json.loads((folder / f"{variant}_seed{s}" / "metrics.json").read_text(encoding="utf-8"))
        macro_list.append([x * 100.0 for x in m["metrics_summary"]["macro_a"]])
        route_list.append([st["eval_stats"]["route_accuracy"] * 100.0 for st in m["stages"]])
        oracle_list.append([st["eval_stats"]["oracle_route_accuracy"] * 100.0 for st in m["stages"]])
    out = {}
    for name, arr in (("macro", macro_list), ("route", route_list), ("oracle", oracle_list)):
        a = np.asarray(arr, dtype=float)
        out[name] = (a.mean(axis=0), a.std(axis=0, ddof=1))
    return out


def _coords_with_err(means: np.ndarray, stds: np.ndarray) -> str:
    return " ".join(f"({i+1},{m:.2f}) +- (0,{s:.2f})" for i, (m, s) in enumerate(zip(means, stds)))


def build_architecture_tex() -> str:
    return PREAMBLE + r"""\begin{document}
\begin{tikzpicture}[
  font=\footnotesize,
  node distance=5mm and 7mm,
  box/.style={draw=#1, fill=#1!10, rounded corners=2.5pt, line width=0.8pt, align=center, inner sep=4.5pt, minimum height=9mm},
  frozen/.style={draw=oiBlue, fill=bgBlue, rounded corners=2.5pt, line width=0.9pt, align=center, inner sep=4.5pt, minimum height=10mm},
  train/.style={draw=oiOrange, fill=bgOrange, rounded corners=2.5pt, line width=0.9pt, align=center, inner sep=4.5pt, minimum height=10mm},
  mem/.style={draw=oiGreen, fill=bgGreen, rounded corners=2.5pt, line width=0.9pt, align=center, inner sep=4.5pt, minimum height=10mm},
  arr/.style={-{Latex[length=2.1mm,width=1.4mm]}, line width=0.75pt, color=oiGray},
  darr/.style={-{Latex[length=2.1mm,width=1.4mm]}, line width=0.8pt, dashed, color=oiPurple},
  lbl/.style={font=\scriptsize, text=oiGray, align=center}
]

% Input
\node[box=oiGray, minimum width=24mm] (inp) {\textbf{Câu đầu vào $x$}\\{\scriptsize\texttt{[E1]..[/E1], [E2]..[/E2]}}};

% Two BERT branches (spaced cleanly)
\node[frozen, above right=5mm and 11mm of inp, minimum width=31mm] (f0) {\textbf{Nhánh truy vấn $f_0(x)$}\\{\scriptsize BERT đóng băng 100\%}\\{\scriptsize $q \in \mathbb{R}^{1536}$}};
\node[frozen, below right=5mm and 11mm of inp, minimum width=31mm] (fp) {\textbf{Nhánh prompt $f(x, P_r)$}\\{\scriptsize BERT đóng băng + Kho $P_r$}\\{\scriptsize $z \in \mathbb{R}^{1536}$ ($L_p=8$)}};

% Frozen projections
\node[frozen, right=7mm of f0, minimum width=25mm] (uq) {\textbf{Chiếu cố định $U_q$}\\{\scriptsize \texttt{IDQ1536} / \texttt{ORTH768}}\\{\scriptsize $a \in \mathbb{R}^{p_q}$}};
\node[frozen, right=7mm of fp, minimum width=25mm] (uz) {\textbf{Chiếu cố định $U_z$}\\{\scriptsize \texttt{ORTH256} bất biến}\\{\scriptsize $b \in \mathbb{R}^{p_z}$}};

% CPU Statistical Memory Bank & Sampler
\node[mem, right=8mm of uq, minimum width=35mm] (bank) {\textbf{Ngân hàng thống kê CPU}\\{\scriptsize $\mu_c, K_c$ (co rút $\lambda=0.1$)}\\{\scriptsize Phần bù Schur $(B_c, R_c^{\text{eff}})$}};
\node[mem, right=8mm of uz, minimum width=35mm] (samp) {\textbf{Bộ sinh ẩn (Giai đoạn 4)}\\{\scriptsize \texttt{C4}: ghép cặp Schur $(a_s, b_s)$}\\{\scriptsize \texttt{C2}: biên độc lập $(K_{aa}^{\text{eff}}, K_{bb}^{\text{eff}})$}};

% Heads
\node[train, right=9mm of bank, minimum width=33mm] (gq) {\textbf{Bộ định tuyến $g_q(a)$}\\{\scriptsize MLP512 + Dropout 0.3}\\{\scriptsize Cosine $s=20$, \texttt{Rel-LSE}}};
\node[train, right=9mm of samp, minimum width=33mm] (gz) {\textbf{Bộ phân lớp $g_z(b)$}\\{\scriptsize Cosine mở rộng ($s=20$)}\\{\scriptsize Dự đoán trên toàn bộ $\mathcal{S}_t$}};

% Coupled loss (placed cleanly below gz)
\node[train, below=7mm of gz, minimum width=35mm] (loss) {\textbf{Hàm mất mát ghép nối}\\{\scriptsize $\alpha\mathrm{CE}_z + \beta\mathrm{CE}_q + \gamma\mathrm{JS}(p_r, p_c A^\top)$}\\{\scriptsize Cân bằng 1:1 + Cosine LR}};

% Forward arrows
\draw[arr] (inp.east) -- ++(4mm,0) |- (f0.west);
\draw[arr] (inp.east) -- ++(4mm,0) |- (fp.west);
\draw[arr] (f0) -- (uq);
\draw[arr] (fp) -- (uz);

\draw[arr] (uq.east) -- (bank.west);
\draw[arr] (uz.east) -- ++(3.5mm,0) |- ([yshift=-2.5mm]bank.west);
\draw[arr] (bank.south) -- (samp.north);

% Synthetic samples to heads
\draw[arr] (samp.east) -- ++(4.2mm,0) |- ([yshift=-2.5mm]gq.west);
\draw[arr] (samp.east) -- (gz.west);

% Real samples bypass (above top row and below bottom row, zero overlap)
\draw[arr] (uq.north) -- ++(0,4.5mm) -| node[pos=0.25, above, lbl] {Mẫu thật $a$ (cân bằng 1:1)} ([xshift=-5mm]gq.north);
\draw[arr] (uz.south) -- ++(0,-6mm) -| node[pos=0.28, below, lbl] {Mẫu thật $b$ (cân bằng 1:1)} ([xshift=-20mm,yshift=-3.5mm]gz.south) |- ([yshift=-2.5mm]gz.west);

% Heads to coupled loss
\draw[arr] (gq.east) -- ++(6.5mm,0) |- (loss.east);
\draw[arr] (gz.south) -- (loss.north);

% Inference routing feedback (routes cleanly around left gap between inp and f0/fp)
\draw[darr] ([xshift=5mm]gq.north) -- ++(0,9.5mm) -| node[pos=0.28, above, font=\scriptsize, text=oiPurple] {Suy luận không mã tác vụ: chọn $\hat{r}=\arg\max_r \ell_{\text{route}}(a)_r \rightarrow$ nạp $P_{\hat{r}}$ (2 lượt BERT)} ($(inp.east)+(7.5mm,0)$) |- ([yshift=2.5mm]fp.west);

% Clean bottom legend below entire diagram
\node[anchor=north, font=\scriptsize] at ($(current bounding box.south)+(0,-3.5mm)$) {%
  \tikz\draw[draw=oiBlue,fill=bgBlue,rounded corners=1pt] (0,0) rectangle (3.5mm,2.5mm); Đóng băng / Bất biến \quad
  \tikz\draw[draw=oiGreen,fill=bgGreen,rounded corners=1pt] (0,0) rectangle (3.5mm,2.5mm); Thống kê CPU ($M_{\text{raw}}=0, M_{\text{feat}}=0$) \quad
  \tikz\draw[draw=oiOrange,fill=bgOrange,rounded corners=1pt] (0,0) rectangle (3.5mm,2.5mm); Tham số cập nhật Giai đoạn 4 \quad
  \tikz\draw[darr] (0,1.2mm) -- (5mm,1.2mm); Luồng suy luận%
};

\end{tikzpicture}
\end{document}
"""


def build_learning_curves_tex() -> str:
    fr_c2 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_fewrel", "C2")
    fr_c4 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_fewrel", "C4")
    ta_c2 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_tacred", "C2")
    ta_c4 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_tacred", "C4")

    return PREAMBLE + rf"""\begin{{document}}
\begin{{tikzpicture}}
\begin{{axis}}[
  name=ax1,
  width=7.4cm, height=5.8cm,
  title={{(a) FewRel ($10\times 8$, 5 hạt giống)}},
  xlabel={{Tác vụ ($t$)}},
  ylabel={{Độ chính xác (\%)}},
  xmin=1, xmax=10, ymin=72, ymax=101,
  xtick={{1,2,3,4,5,6,7,8,9,10}},
  ytick={{75,80,85,90,95,100}},
  grid=major,
  grid style={{dashed, gray!30}},
  tick label style={{font=\scriptsize}},
  label style={{font=\footnotesize}},
  title style={{font=\footnotesize\bfseries}},
  legend to name=sharedleg,
  legend columns=4,
  legend style={{font=\scriptsize, draw=gray!50, /tikz/every even column/.append style={{column sep=0.3cm}}}}
]
\addplot[oiGreen, thick, dashed, mark=triangle*, mark size=1.6pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*fr_c4["oracle"])} }};
\addlegendentry{{Oracle@t (C4)}}
\addplot[oiPurple, thick, dotted, mark=diamond*, mark size=1.7pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*fr_c4["route"])} }};
\addlegendentry{{Route@t (C4)}}
\addplot[oiBlue, very thick, mark=*, mark size=1.6pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*fr_c2["macro"])} }};
\addlegendentry{{Macro@t (C2)}}
\addplot[oiOrange, very thick, mark=square*, mark size=1.4pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*fr_c4["macro"])} }};
\addlegendentry{{Macro@t (C4)}}
\end{{axis}}

\begin{{axis}}[
  name=ax2,
  at={{($(ax1.east)+(1.15cm,0)$)}}, anchor=west,
  width=7.4cm, height=5.8cm,
  title={{(b) TACRED ($10\times 4$, 5 hạt giống)}},
  xlabel={{Tác vụ ($t$)}},
  xmin=1, xmax=10, ymin=72, ymax=101,
  xtick={{1,2,3,4,5,6,7,8,9,10}},
  ytick={{75,80,85,90,95,100}},
  grid=major,
  grid style={{dashed, gray!30}},
  tick label style={{font=\scriptsize}},
  label style={{font=\footnotesize}},
  title style={{font=\footnotesize\bfseries}}
]
\addplot[oiGreen, thick, dashed, mark=triangle*, mark size=1.6pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*ta_c4["oracle"])} }};
\addplot[oiPurple, thick, dotted, mark=diamond*, mark size=1.7pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*ta_c4["route"])} }};
\addplot[oiBlue, very thick, mark=*, mark size=1.6pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*ta_c2["macro"])} }};
\addplot[oiOrange, very thick, mark=square*, mark size=1.4pt, error bars/.cd, y dir=both, y explicit]
  coordinates {{ {_coords_with_err(*ta_c4["macro"])} }};
\end{{axis}}

\node[below=8.5mm of $(ax1.south)!0.5!(ax2.south)$] {{\pgfplotslegendfromname{{sharedleg}}}};
\end{{tikzpicture}}
\end{{document}}
"""


def build_progression_tex() -> str:
    specs = [
        ("C0", "runs/jclr_10task_fewrel_seed2021/ORTH256_REL_C0"),
        ("C4 (gốc)", "runs/jclr_10task_fewrel_seed2021/ORTH256_REL_T3_C4"),
        ("C8 Ridge", "runs/jclr_router_fix/FIX_ORTH768_RIDGE_C8_T10"),
        ("+Bal+MLP", "runs/jclr_router_fix/FIX_ORTH768_MLP512_C4_T10"),
        ("ORTH768+Reg", "runs/jclr_router_opt/OPT_ORTH768_DROP03_C4_T10"),
        ("IDQ1536+Reg", "runs/jclr_router_opt/OPT_IDQ1536_DROP03_C4_T10"),
    ]
    t10_pts, rt_pts, or_pts = [], [], []
    labels = []
    for idx, (lbl, rel) in enumerate(specs, 1):
        m = json.loads((REPO_ROOT / rel / "metrics.json").read_text(encoding="utf-8"))
        ev = m["stages"][-1]["eval_stats"]
        t10 = m["metrics_summary"]["final_macro"] * 100.0
        rt = ev["route_accuracy"] * 100.0
        orc = ev["oracle_route_accuracy"] * 100.0
        t10_pts.append(f"({idx},{t10:.2f})")
        rt_pts.append(f"({idx},{rt:.2f})")
        or_pts.append(f"({idx},{orc:.2f})")
        labels.append(lbl)

    xtick_lbls = ",".join(labels)
    return PREAMBLE + rf"""\begin{{document}}
\begin{{tikzpicture}}
\begin{{axis}}[
  ybar,
  width=14.6cm, height=6.4cm,
  bar width=7.5pt,
  enlarge x limits=0.11,
  ymin=0, ymax=109,
  ylabel={{Độ chính xác tại $T_{{10}}$ (\%)}},
  xtick={{1,2,3,4,5,6}},
  xticklabels={{{xtick_lbls}}},
  xticklabel style={{font=\scriptsize}},
  ytick={{0,20,40,60,80,100}},
  yticklabel style={{font=\scriptsize}},
  label style={{font=\footnotesize}},
  grid=major,
  ymajorgrids=true,
  xmajorgrids=false,
  grid style={{dashed, gray!30}},
  legend style={{at={{(0.5,1.03)}}, anchor=south, legend columns=3, font=\scriptsize, draw=gray!50}},
  nodes near coords,
  nodes near coords style={{font=\tiny, rotate=90, anchor=west}},
  every node near coord/.append style={{/pgf/number format/fixed, /pgf/number format/fixed zerofill, /pgf/number format/precision=1}}
]
\addplot[fill=oiBlue!85, draw=oiBlue] coordinates {{ {' '.join(t10_pts)} }};
\addlegendentry{{T10 Clean (\%)}}
\addplot[fill=oiOrange!85, draw=oiOrange] coordinates {{ {' '.join(rt_pts)} }};
\addlegendentry{{Route@10 (\%)}}
\addplot[fill=oiGreen!80, draw=oiGreen] coordinates {{ {' '.join(or_pts)} }};
\addlegendentry{{Oracle@10 (\%)}}
\end{{axis}}
\end{{tikzpicture}}
\end{{document}}
"""


def build_pareto_tex() -> str:
    def _pt(rel: str, mem_key: str) -> tuple[float, float]:
        m = json.loads((REPO_ROOT / rel / "metrics.json").read_text(encoding="utf-8"))
        mib = m["memory_bytes"][mem_key] / (1024.0 ** 2)
        t10 = m["metrics_summary"]["final_macro"] * 100.0
        return (mib, t10)

    fr_c2_5 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_fewrel", "C2")["macro"][0][-1]
    fr_c4_5 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_fewrel", "C4")["macro"][0][-1]
    ta_c2_5 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_tacred", "C2")["macro"][0][-1]
    ta_c4_5 = _load_curves(REPO_ROOT / "runs/jclr_multiseed_tacred", "C4")["macro"][0][-1]

    fr_orth768_c2 = _pt("runs/jclr_router_fix/FIX_ORTH768_MLP512_C2_T10", "independent_marginal_info_bytes")
    fr_orth768_opt = _pt("runs/jclr_router_opt/OPT_ORTH768_DROP03_C4_T10", "information_bearing_bytes")
    fr_ridge = _pt("runs/jclr_router_fix/FIX_ORTH768_RIDGE_C8_T10", "information_bearing_bytes")
    ta_orth768_opt = _pt("runs/jclr_tacred_10task/TACRED_ORTH768_DROP03_C4", "information_bearing_bytes")

    return PREAMBLE + rf"""\begin{{document}}
\begin{{tikzpicture}}
\begin{{axis}}[
  width=14.4cm, height=6.2cm,
  xlabel={{Bộ nhớ thống kê mang thông tin — InfoMem (MiB)}},
  ylabel={{Độ chính xác cuối T10 Clean (\%)}},
  xmin=40, xmax=540, ymin=74, ymax=86.6,
  xtick={{50,100,150,200,250,300,350,400,450,500}},
  ytick={{74,76,78,80,82,84,86}},
  grid=major,
  grid style={{dashed, gray!30}},
  tick label style={{font=\scriptsize}},
  label style={{font=\footnotesize}},
  legend style={{at={{(0.5,1.04)}}, anchor=south, legend columns=2, font=\scriptsize, draw=gray!50, fill=white, /tikz/every even column/.append style={{column sep=0.4cm}}}}
]
\addplot[oiBlue, very thick, mark=*, mark size=2.4pt] coordinates {{
  ({fr_orth768_c2[0]:.1f},{fr_orth768_c2[1]:.2f})
  ({fr_orth768_opt[0]:.1f},{fr_orth768_opt[1]:.2f})
  (370.8,{fr_c2_5:.2f})
}};
\addlegendentry{{FewRel (Biên Pareto \texttt{{C2}}/\texttt{{ORTH768}})}}

\addplot[oiOrange, only marks, mark=square*, mark size=2.4pt] coordinates {{
  (490.8,{fr_c4_5:.2f})
  ({fr_ridge[0]:.1f},{fr_ridge[1]:.2f})
}};
\addlegendentry{{FewRel (\texttt{{C4 IDQ1536}}, \texttt{{C8 Ridge}})}}

\addplot[oiGreen, very thick, dashed, mark=triangle*, mark size=2.6pt] coordinates {{
  ({ta_orth768_opt[0]:.1f},{ta_orth768_opt[1]:.2f})
  (185.4,{ta_c2_5:.2f})
}};
\addlegendentry{{TACRED (\texttt{{ORTH768}}, \texttt{{C2 IDQ1536}} 5-seed)}}

\addplot[oiPurple, only marks, mark=diamond*, mark size=2.7pt] coordinates {{
  (245.4,{ta_c4_5:.2f})
}};
\addlegendentry{{TACRED (\texttt{{C4 IDQ1536}} 5-seed)}}

% Clean non-overlapping annotations
\node[font=\scriptsize, anchor=north, text=oiBlue] at (axis cs:102,81.65) {{\texttt{{ORTH768 C2}} (82.04\%)}};
\node[font=\scriptsize, anchor=south, text=oiBlue] at (axis cs:162,84.15) {{\texttt{{ORTH768+Reg}} (83.78\%)}};
\node[font=\scriptsize, anchor=south, text=oiBlue] at (axis cs:370.8,84.80) {{\textbf{{\texttt{{C2 IDQ1536}} (84.40\%, -24.5\% mem)}}}};
\node[font=\scriptsize, anchor=north, text=oiOrange] at (axis cs:486,84.00) {{\texttt{{C4 IDQ1536}} (84.44\%)}};
\node[font=\scriptsize, anchor=south, text=oiOrange] at (axis cs:160.5,77.15) {{\texttt{{C8 Ridge}} (76.78\%)}};

\node[font=\scriptsize, anchor=north west, text=oiGreen] at (axis cs:48,76.25) {{\texttt{{TACRED ORTH768}} (76.63\%)}};
\node[font=\scriptsize, anchor=north, text=oiGreen] at (axis cs:185.4,75.40) {{\texttt{{TACRED C2}} (75.87\%)}};
\node[font=\scriptsize, anchor=west, text=oiPurple] at (axis cs:252,76.00) {{\texttt{{TACRED C4}} (75.98\%, +60 MiB)}};
\end{{axis}}
\end{{tikzpicture}}
\end{{document}}
"""


def main() -> None:
    generators = {
        "architecture": build_architecture_tex,
        "learning_curves_5seed": build_learning_curves_tex,
        "progression_fewrel": build_progression_tex,
        "pareto_memory_accuracy": build_pareto_tex,
    }
    for name, fn in generators.items():
        tex_path = FIG_DIR / f"{name}.tex"
        tex_path.write_text(fn(), encoding="utf-8")
        subprocess.run(["tectonic", str(tex_path)], cwd=FIG_DIR, check=True)
        print(f"Built {FIG_DIR / (name + '.pdf')}")


if __name__ == "__main__":
    main()
