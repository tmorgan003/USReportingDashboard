"""Settings, refresh the underlying data for one report, one source, or everything."""
import os
import time

import pandas as pd
import streamlit as st

from data_sources import SOURCES

st.header("Settings")
st.caption("Re-fetch report data straight from each source's API. Refreshing overwrites the matching CSV in data/ and clears the app's cache so every open report picks up the new data.")

if st.button("Refresh all reports", type="primary"):
    for group in SOURCES:
        for report in group["reports"]:
            if report.get("manual_only"):
                continue
            try:
                n = report["fetch"]()
                st.session_state[f"status:{report['csv']}"] = ("ok", n, time.strftime("%Y-%m-%d %H:%M:%S"))
            except Exception as e:
                st.session_state[f"status:{report['csv']}"] = ("error", str(e), time.strftime("%Y-%m-%d %H:%M:%S"))
    st.cache_data.clear()
    st.rerun()

st.divider()

for group in SOURCES:
    needs_key = group.get("needs_key")
    key_missing = needs_key and not os.environ.get(needs_key)

    with st.expander(f"{group['group']} ({len(group['reports'])} reports)", expanded=False):
        if key_missing:
            st.warning(f"{needs_key} isn't set, reports in this source can't be refreshed until it is.")

        if st.button(f"Refresh all {group['group']} reports", key=f"refresh-group:{group['group']}", disabled=bool(key_missing)):
            for report in group["reports"]:
                if report.get("manual_only"):
                    continue
                try:
                    n = report["fetch"]()
                    st.session_state[f"status:{report['csv']}"] = ("ok", n, time.strftime("%Y-%m-%d %H:%M:%S"))
                except Exception as e:
                    st.session_state[f"status:{report['csv']}"] = ("error", str(e), time.strftime("%Y-%m-%d %H:%M:%S"))
            st.cache_data.clear()
            st.rerun()

        for report in group["reports"]:
            path = f"data/{report['csv']}"
            mtime = os.path.getmtime(path) if os.path.exists(path) else None
            rows = len(pd.read_csv(path)) if os.path.exists(path) else 0

            col_name, col_meta, col_btn = st.columns([3, 3, 2])
            col_name.markdown(f"**{report['label']}**")
            if mtime:
                col_meta.caption(f"{rows:,} rows · last fetched {time.strftime('%Y-%m-%d %H:%M', time.localtime(mtime))}")
            else:
                col_meta.caption("no local file yet")

            if report.get("manual_only"):
                col_btn.button("Manual only", key=f"btn:{report['csv']}", disabled=True)
            elif col_btn.button("Refresh", key=f"btn:{report['csv']}", disabled=bool(key_missing)):
                try:
                    n = report["fetch"]()
                    st.session_state[f"status:{report['csv']}"] = ("ok", n, time.strftime("%Y-%m-%d %H:%M:%S"))
                    st.cache_data.clear()
                    st.rerun()
                except Exception as e:
                    st.session_state[f"status:{report['csv']}"] = ("error", str(e), time.strftime("%Y-%m-%d %H:%M:%S"))

            status = st.session_state.get(f"status:{report['csv']}")
            if status:
                kind, detail, when = status
                if kind == "ok":
                    st.success(f"Refreshed at {when}, {detail:,} rows written.")
                else:
                    st.error(f"Refresh failed at {when}: {detail}")

            if report.get("manual_only"):
                st.caption(report.get("reason", ""))
