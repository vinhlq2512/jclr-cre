# JCLR-CRE — Colab T4 Split Batches (`[2121..2521]`)

Toàn bộ 80 lượt chạy ablation còn thiếu được chia thành **10 notebook nhỏ** (~3.6–5.6 giờ/notebook trên **Colab T4**).
- Mọi batch đều lưu về cùng thư mục Google Drive `runs/jclr_ablations_fewrel/` và `runs/jclr_ablations_tacred/`, nên có thể **chạy song song nhiều phiên T4** mà không xung đột file.
- Khi hoàn tất tất cả các batch, mở Cell 4 của `../jclr_ablations_all_seed2121_2521.ipynb` (hoặc chạy `python experiments/summarize_runs.py`) để tổng hợp trọn bảng `C0–C9`.

| Notebook | Dataset | Biến thể | Số runs | Dự kiến (T4) | Mức ưu tiên | Colab |
|---|---|---|---:|---:|---|---|
| `jclr_t4_fewrel_01_c1.ipynb` | **FEWREL** | `C1` | 5 | ~5.2 giờ | Ưu tiên 1 (cốt lõi) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_01_c1.ipynb) |
| `jclr_t4_fewrel_02_c2orth.ipynb` | **FEWREL** | `C2_ORTH768` | 5 | ~3.6 giờ | Ưu tiên 1 (Pareto) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_02_c2orth.ipynb) |
| `jclr_t4_fewrel_03_c7.ipynb` | **FEWREL** | `C7` | 5 | ~4.5 giờ | Ưu tiên 1 (cốt lõi) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_03_c7.ipynb) |
| `jclr_t4_fewrel_04_c8_c0.ipynb` | **FEWREL** | `C8, C0` | 10 | ~4.4 giờ | Ưu tiên 1 (cốt lõi) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_04_c8_c0.ipynb) |
| `jclr_t4_fewrel_05_c3.ipynb` | **FEWREL** | `C3` | 5 | ~5.6 giờ | Ưu tiên 2 (bổ sung bảng C0-C9) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_05_c3.ipynb) |
| `jclr_t4_fewrel_06_c5.ipynb` | **FEWREL** | `C5` | 5 | ~5.6 giờ | Ưu tiên 2 (bổ sung bảng C0-C9) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_06_c5.ipynb) |
| `jclr_t4_fewrel_07_c9.ipynb` | **FEWREL** | `C9` | 5 | ~5.2 giờ | Ưu tiên 2 (bổ sung bảng C0-C9) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_fewrel_07_c9.ipynb) |
| `jclr_t4_tacred_01_c1_c2orth_c0.ipynb` | **TACRED** | `C1, C2_ORTH768, C0` | 15 | ~5.0 giờ | Ưu tiên 1 (cốt lõi) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_tacred_01_c1_c2orth_c0.ipynb) |
| `jclr_t4_tacred_02_c7_c8_c9.ipynb` | **TACRED** | `C7, C8, C9` | 15 | ~5.2 giờ | Ưu tiên 1 + C9 | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_tacred_02_c7_c8_c9.ipynb) |
| `jclr_t4_tacred_03_c3_c5.ipynb` | **TACRED** | `C3, C5` | 10 | ~4.2 giờ | Ưu tiên 2 (bổ sung bảng C0-C9) | [Open in Colab](https://colab.research.google.com/github/vinhlq2512/jclr-cre/blob/main/notebooks/t4_batches/jclr_t4_tacred_03_c3_c5.ipynb) |
