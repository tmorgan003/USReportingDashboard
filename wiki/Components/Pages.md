# Components: pages

[Home](../Home.md) · [Architecture](../Architecture.md)

## `pages/1_Air_Quality.py`

90 lines.

**Dependencies (imports):** `common`, `common.build_category_chart`, `common.build_comparison_chart`, `common.build_trend_chart`, `common.compute_kpis`, `common.generate_insights`, `common.inject_style`, `pandas`, `streamlit`

**Functions/Methods:**

| Name | Parameters | Line |
|---|---|---|
| `load_data` | `path: str = DATA_PATH` | 21 |
| `filter_data` | `df: pd.DataFrame, time_range: tuple[int, int], states: list[str]` | 27 |

## `pages/2_Electric_Vehicles.py`

85 lines.

**Dependencies (imports):** `common`, `common.build_category_chart`, `common.build_comparison_chart`, `common.build_trend_chart`, `common.compute_kpis`, `common.generate_insights`, `common.inject_style`, `pandas`, `streamlit`

**Functions/Methods:**

| Name | Parameters | Line |
|---|---|---|
| `load_data` | `path: str = DATA_PATH` | 15 |
| `filter_data` | `df: pd.DataFrame, time_range: tuple[int, int], counties: list[str]` | 22 |

## `pages/3_Powerball.py`

84 lines.

**Dependencies (imports):** `common`, `common.build_category_chart`, `common.build_comparison_chart`, `common.build_trend_chart`, `common.compute_kpis`, `common.generate_insights`, `common.inject_style`, `pandas`, `streamlit`

**Functions/Methods:**

| Name | Parameters | Line |
|---|---|---|
| `load_data` | `path: str = DATA_PATH` | 14 |
| `filter_data` | `df: pd.DataFrame, time_range: tuple[int, int], numbers: list[str]` | 21 |

## `pages/4_Baby_Names.py`

85 lines.

**Dependencies (imports):** `common`, `common.build_category_chart`, `common.build_comparison_chart`, `common.build_trend_chart`, `common.compute_kpis`, `common.generate_insights`, `common.inject_style`, `pandas`, `streamlit`

**Functions/Methods:**

| Name | Parameters | Line |
|---|---|---|
| `load_data` | `path: str = DATA_PATH` | 15 |
| `filter_data` | `df: pd.DataFrame, time_range: tuple[int, int], names: list[str]` | 18 |

## `pages/5_Crime.py`

80 lines.

**Dependencies (imports):** `common`, `common.build_category_chart`, `common.build_comparison_chart`, `common.build_trend_chart`, `common.compute_kpis`, `common.generate_insights`, `common.inject_style`, `pandas`, `streamlit`

**Functions/Methods:**

| Name | Parameters | Line |
|---|---|---|
| `load_data` | `path: str = DATA_PATH` | 14 |
| `filter_data` | `df: pd.DataFrame, time_range: tuple[int, int], areas: list[str]` | 17 |

---
_Purpose and side-effect notes above are inferred from imports/calls found in source (e.g. db/network client usage implies a data or network side effect). Confirm against the actual code for anything critical._