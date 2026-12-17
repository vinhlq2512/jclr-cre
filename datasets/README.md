# Track B Datasets

- `data_with_marker.json` & `id2rel.json`: **FewRel** (`80` relations × `700` examples = `56,000`), formatted with entity markers matching `WAVE-CRE`.
- `id2rel_tacred.json`: Label vocabulary for the `40` positive **TACRED** relations (`no_relation` excluded).
- `data_with_marker_tacred.json`: **Excluded from this public repository** due to LDC TACRED licensing. To run TACRED experiments locally or on Google Colab, place your licensed `data_with_marker_tacred.json` in `datasets/data_with_marker_tacred.json` (already gitignored).
