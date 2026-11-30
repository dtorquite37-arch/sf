import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Bantay Presyo Dashboard",
    page_icon="📊",
    layout="wide"
)

REQUIRED_COLUMNS = [
    "Date", "Commodity_Group", "Commodity", "Unit",
    "Low_PHP", "High_PHP", "Prevailing_PHP", "Average_PHP"
]

st.title("Bantay Presyo Dashboard")
st.caption("San Francisco Public Market, Agusan del Sur")

st.info(
    "This starter dashboard summarizes recorded price movements. "
    "Its Rising, Stable, and Falling labels are based on observed week-to-week "
    "price changes; they are not machine-learning forecasts."
)

uploaded_file = st.sidebar.file_uploader("Upload cleaned CSV dataset", type=["csv"])

if uploaded_file is None:
    st.warning("Upload your cleaned Bantay Presyo CSV file to display the dashboard.")
    st.markdown(
        """
        **Expected CSV columns:**
        `Date`, `Commodity_Group`, `Commodity`, `Unit`, `Low_PHP`,
        `High_PHP`, `Prevailing_PHP`, and `Average_PHP`.

        You can use the cleaned sample CSV prepared for this project.
        """
    )
    st.stop()

try:
    df = pd.read_csv(uploaded_file)
except Exception as exc:
    st.error(f"Unable to read the CSV file: {exc}")
    st.stop()

missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
if missing:
    st.error("The CSV is missing required columns: " + ", ".join(missing))
    st.stop()

df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
numeric_columns = ["Low_PHP", "High_PHP", "Prevailing_PHP", "Average_PHP"]
for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=["Date", "Commodity", "Prevailing_PHP"]).copy()
df["Commodity_Group"] = df["Commodity_Group"].fillna("Unspecified")
df["Unit"] = df["Unit"].fillna("")
df = df.sort_values("Date")

if df.empty:
    st.error("No usable records were found in the uploaded CSV.")
    st.stop()

st.sidebar.header("Dashboard Filters")
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Monitoring period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

groups = sorted(df["Commodity_Group"].dropna().unique().tolist())
selected_groups = st.sidebar.multiselect(
    "Commodity group",
    groups,
    default=groups
)

commodities = sorted(
    df[df["Commodity_Group"].isin(selected_groups)]["Commodity"].dropna().unique().tolist()
)
selected_commodities = st.sidebar.multiselect(
    "Commodity",
    commodities,
    default=commodities
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, list) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered = df[
    (df["Date"].dt.date >= start_date)
    & (df["Date"].dt.date <= end_date)
    & (df["Commodity_Group"].isin(selected_groups))
    & (df["Commodity"].isin(selected_commodities))
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# Calculate changes per commodity/specification/unit across available monitoring dates.
identity_columns = ["Commodity_Group", "Commodity", "Unit"]
if "Specification" in filtered.columns:
    identity_columns.append("Specification")

trend_data = filtered.sort_values("Date").copy()
trend_data["Previous_Prevailing_PHP"] = (
    trend_data.groupby(identity_columns)["Prevailing_PHP"].shift(1)
)
trend_data["Price_Change_Percent"] = (
    (trend_data["Prevailing_PHP"] - trend_data["Previous_Prevailing_PHP"])
    / trend_data["Previous_Prevailing_PHP"].replace(0, pd.NA)
) * 100

def classify_change(value):
    if pd.isna(value):
        return "Insufficient history"
    if value > 5:
        return "Rising"
    if value < -5:
        return "Falling"
    return "Stable"

trend_data["Trend"] = trend_data["Price_Change_Percent"].apply(classify_change)
latest = (
    trend_data.sort_values("Date")
    .groupby(identity_columns, dropna=False)
    .tail(1)
    .copy()
)

rising_count = int((latest["Trend"] == "Rising").sum())
stable_count = int((latest["Trend"] == "Stable").sum())
falling_count = int((latest["Trend"] == "Falling").sum())

st.subheader("Price Trend Overview")
metric_cols = st.columns(4)
metric_cols[0].metric("Commodity records", f"{len(filtered):,}")
metric_cols[1].metric("Rising", rising_count)
metric_cols[2].metric("Stable", stable_count)
metric_cols[3].metric("Falling", falling_count)

left, right = st.columns([2, 1])
with left:
    st.subheader("Historical Price Trend")
    chart_data = filtered.copy()
    chart_data["Commodity_Label"] = (
        chart_data["Commodity"].astype(str)
        + " ("
        + chart_data["Unit"].astype(str)
        + ")"
    )
    chart_commodities = sorted(chart_data["Commodity_Label"].unique())
    chosen_for_chart = st.multiselect(
        "Choose commodities to display",
        chart_commodities,
        default=chart_commodities[: min(5, len(chart_commodities))]
    )
    chart_data = chart_data[chart_data["Commodity_Label"].isin(chosen_for_chart)]
    if not chart_data.empty:
        fig = px.line(
            chart_data,
            x="Date",
            y="Prevailing_PHP",
            color="Commodity_Label",
            markers=True,
            labels={
                "Date": "Monitoring date",
                "Prevailing_PHP": "Prevailing price (PHP)",
                "Commodity_Label": "Commodity"
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.caption("Select at least one commodity to display its price trend.")

with right:
    st.subheader("Latest Trend Distribution")
    distribution = pd.DataFrame({
        "Trend": ["Rising", "Stable", "Falling"],
        "Count": [rising_count, stable_count, falling_count]
    })
    if distribution["Count"].sum() > 0:
        fig = px.pie(distribution, names="Trend", values="Count", hole=0.45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.caption("Not enough consecutive observations to classify trends.")

st.subheader("Price Watch")
watch_columns = identity_columns + [
    "Date", "Prevailing_PHP", "Previous_Prevailing_PHP",
    "Price_Change_Percent", "Trend"
]
watch = latest[watch_columns].sort_values(
    ["Trend", "Commodity"], ascending=[True, True]
)
st.dataframe(
    watch.rename(columns={
        "Commodity_Group": "Commodity Group",
        "Commodity": "Commodity",
        "Unit": "Unit",
        "Specification": "Specification",
        "Date": "Latest Monitoring Date",
        "Prevailing_PHP": "Latest Prevailing Price (PHP)",
        "Previous_Prevailing_PHP": "Previous Price (PHP)",
        "Price_Change_Percent": "Change (%)",
        "Trend": "Observed Trend"
    }),
    use_container_width=True,
    hide_index=True
)

st.subheader("Alerts and Decision Support")
alerts = latest[latest["Trend"].isin(["Rising", "Falling"])].copy()
if alerts.empty:
    st.success("No commodities currently meet the ±5% price-change alert threshold.")
else:
    for _, row in alerts.iterrows():
        change = row["Price_Change_Percent"]
        direction = row["Trend"]
        st.warning(
            f'{row["Commodity"]}: {direction} by {change:.2f}% '
            f'(latest prevailing price: PHP {row["Prevailing_PHP"]:.2f}). '
            "Suggested action: verify the latest market price and consider closer monitoring."
        )

st.caption(
    "Classification rule: above +5% = Rising; below -5% = Falling; "
    "between -5% and +5% = Stable. The first available observation for each "
    "commodity has no previous price for comparison. Thresholds should be "
    "reviewed and justified using the complete research dataset."
)

st.subheader("Download Filtered Records")
csv_bytes = filtered.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Download filtered CSV",
    data=csv_bytes,
    file_name="bantay_presyo_filtered_records.csv",
    mime="text/csv"
)
