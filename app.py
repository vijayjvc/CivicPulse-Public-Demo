import pandas as pd
import streamlit as st

DATA_FILE = "data/synthetic_dockets.csv"
st.set_page_config(page_title="CivicPulse | Public Demo", page_icon="⚡", layout="wide")

st.title("CivicPulse – Service Analytics Demo")
st.caption("Interactive internship prototype | Demonstration period: Nov 2025 – Oct 2026")
st.warning(
    "DEMO DATA ONLY — This dashboard uses entirely synthetic records created for demonstration. "
    "It does not contain actual VUVL complaint records, consumer information, or operational results."
)

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)
    df["logged_at"] = pd.to_datetime(df["logged_at"], errors="coerce")
    df["closed_at"] = pd.to_datetime(df["closed_at"], errors="coerce")
    df["restore_hours"] = pd.to_numeric(df["restore_hours"], errors="coerce")
    df["month"] = df["logged_at"].dt.strftime("%Y-%m")
    return df

try:
    data = load_data()
except Exception as exc:
    st.error(f"Unable to load the demonstration dataset: {exc}")
    st.stop()

months = sorted(data["month"].dropna().unique())
categories = sorted(data["nature"].dropna().unique())
areas = sorted(data["subdivision"].dropna().unique())

f1, f2, f3 = st.columns(3)
with f1:
    selected_months = st.multiselect("Reporting month", months, default=months)
with f2:
    selected_categories = st.multiselect("Complaint category", categories, default=categories)
with f3:
    selected_areas = st.multiselect("Service area", areas, default=areas)

filtered = data[
    data["month"].isin(selected_months)
    & data["nature"].isin(selected_categories)
    & data["subdivision"].isin(selected_areas)
].copy()

if filtered.empty:
    st.info("No synthetic records match the selected filters.")
    st.stop()

status = filtered["status"].str.upper()
eligible_count = len(filtered)
closed_count = int(status.eq("CLOSED").sum())
backlog_count = int(status.isin(["OPEN", "IN PROGRESS"]).sum())
closed_durations = filtered.loc[status.eq("CLOSED"), "restore_hours"].dropna()
median_hours = closed_durations.median() if not closed_durations.empty else None
p90_hours = closed_durations.quantile(0.90) if not closed_durations.empty else None

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Demo dockets", f"{eligible_count:,}")
k2.metric("Closed", f"{closed_count:,}")
k3.metric("Open / in progress", f"{backlog_count:,}")
k4.metric("Median time to close", "—" if median_hours is None else f"{median_hours:.1f} hrs")
k5.metric("P90 time to close", "—" if p90_hours is None else f"{p90_hours:.1f} hrs")

left, right = st.columns(2)
with left:
    st.subheader("Dockets by month")
    monthly = filtered.groupby("month").size().reindex(selected_months, fill_value=0)
    st.bar_chart(monthly)
with right:
    st.subheader("Dockets by service area")
    st.bar_chart(filtered.groupby("subdivision").size().sort_values(ascending=False))

st.subheader("Complaint category summary")
category_summary = (
    filtered.groupby("nature")
    .agg(Dockets=("DOCKET_NO", "count"))
    .sort_values("Dockets", ascending=False)
)
st.dataframe(category_summary, use_container_width=True)

# Daily operational view; backlog is carried forward from earlier days.
st.subheader("Daily complaints and backlog")
daily_source = data[
    data["nature"].isin(selected_categories)
    & data["subdivision"].isin(selected_areas)
].copy()
daily_source = daily_source.dropna(subset=["logged_at"])
if not daily_source.empty:
    first_day = daily_source["logged_at"].min().normalize()
    last_day = daily_source["logged_at"].max().normalize()
    calendar = pd.date_range(first_day, last_day, freq="D")
    daily_rows = []
    for day in calendar:
        cutoff = day + pd.Timedelta(days=1)
        logged_n = int(daily_source["logged_at"].between(day, cutoff, inclusive="left").sum())
        closed_n = int(daily_source["closed_at"].between(day, cutoff, inclusive="left").sum())
        pending = daily_source[
            (daily_source["logged_at"] < cutoff)
            & (daily_source["closed_at"].isna() | (daily_source["closed_at"] >= cutoff))
        ]
        ages = (cutoff - pending["logged_at"]).dt.total_seconds() / 3600
        daily_rows.append({
            "Date": day,
            "Complaints logged": logged_n,
            "Complaints closed": closed_n,
            "End-of-day backlog": len(pending),
            "Under 24 hours": int((ages < 24).sum()),
            "24 to 72 hours": int(((ages >= 24) & (ages < 72)).sum()),
            "Over 72 hours": int((ages >= 72).sum()),
        })
    daily = pd.DataFrame(daily_rows).set_index("Date")
    shown = daily[daily.index.strftime("%Y-%m").isin(selected_months)]
    st.line_chart(shown[["Complaints logged", "Complaints closed"]])
    st.line_chart(shown[["End-of-day backlog"]])
    st.subheader("Synthetic backlog ageing")
    st.area_chart(shown[["Under 24 hours", "24 to 72 hours", "Over 72 hours"]])

st.caption(
    "All values are generated for software demonstration. Time-to-close is a synthetic elapsed-time measure, "
    "not a verified restoration-time or regulatory SLA measure."
)
st.download_button(
    "Download filtered synthetic records",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="civicpulse_synthetic_demo_records.csv",
    mime="text/csv",
)
