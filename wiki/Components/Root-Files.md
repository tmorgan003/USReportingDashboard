# Components: (root files)

[Home](../Home.md) · [Architecture](../Architecture.md)

## `Home.py`

23 lines.

**Dependencies (imports):** `common`, `common.inject_style`, `streamlit`

_No functions or classes extracted from this file (may be config, types-only, or use a pattern this scanner doesn't recognize)._

## `common.py`

123 lines.

**Dependencies (imports):** `pandas`, `plotly.express`, `plotly.graph_objects`, `streamlit`

**Functions/Methods:**

| Name | Parameters | Line |
|---|---|---|
| `inject_style` | `—` | 14 |
| `_darken` | `fig: go.Figure` | 45 |
| `top_n_with_other` | `df: pd.DataFrame, cat_col: str, measure_col: str, top_n: int = 10` | 56 |
| `build_trend_chart` | `df: pd.DataFrame, time_col: str, measure_col: str` | 65 |
| `build_category_chart` | `df: pd.DataFrame, cat_col: str, measure_col: str, top_n: int = 10` | 73 |
| `build_comparison_chart` | `df: pd.DataFrame, time_col: str, cat_col: str, measure_col: str, selected: list[str]` | 82 |
| `compute_kpis` | `df: pd.DataFrame, all_time_df: pd.DataFrame, time_col: str, cat_col: str, measure_col: str, time_range: tuple[int, int]` | 90 |
| `generate_insights` | `df: pd.DataFrame, k: dict, time_col: str, cat_col: str, measure_col: str, time_range: tuple[int, int]` | 105 |

---
_Purpose and side-effect notes above are inferred from imports/calls found in source (e.g. db/network client usage implies a data or network side effect). Confirm against the actual code for anything critical._