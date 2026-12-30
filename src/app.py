"""Interactive Streamlit dashboard."""
from pathlib import Path
import calendar
import sys
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.analysis import airline_performance,delay_cause_summary,hourly_performance,load_data,operated_flights,quick_kpis

st.set_page_config(page_title="Flight Delay Analysis",page_icon="✈️",layout="wide")
st.title("✈️ Flight Delay Analysis")
st.markdown("Explore airline reliability, delay patterns, cancellations, and delay recovery in historical U.S. flight records.")
DATA_PATH=ROOT/"flights.csv"

@st.cache_data(show_spinner="Loading and preparing flight data…")
def get_data(path):
    return load_data(path)

if not DATA_PATH.exists():
    st.info("The dataset is not bundled because the source CSV is large. Download it from Kaggle and place the main CSV in the project root as flights.csv.")
    st.link_button("Download dataset from Kaggle","https://www.kaggle.com/datasets/usdot/flight-delays")
    st.stop()
try:
    data=get_data(str(DATA_PATH))
except Exception as exc:
    st.error(f"Dataset could not be loaded: {exc}")
    st.stop()

st.sidebar.header("Filters")
airlines=sorted(data["AIRLINE"].dropna().astype(str).unique().tolist())
chosen_airlines=st.sidebar.multiselect("Airlines",airlines,default=airlines)
df=data[data["AIRLINE"].astype(str).isin(chosen_airlines)].copy()
airports=sorted(df["ORIGIN_AIRPORT"].dropna().astype(str).unique().tolist())
chosen_airports=st.sidebar.multiselect("Origin airports",airports)
if chosen_airports:
    df=df[df["ORIGIN_AIRPORT"].astype(str).isin(chosen_airports)]
if "MONTH" in df.columns:
    months=sorted(df["MONTH"].dropna().astype(int).unique().tolist())
    chosen_months=st.sidebar.multiselect("Months",months,default=months,format_func=lambda m:calendar.month_abbr[m])
    df=df[df["MONTH"].isin(chosen_months)]
if df.empty:
    st.warning("No flights match the selected filters.")
    st.stop()

k=quick_kpis(df)
cards=st.columns(4)
cards[0].metric("Total flights",f"{k['total_flights']:,}")
cards[1].metric("Operated flights",f"{k['operated_flights']:,}")
cards[2].metric("Cancellation rate",f"{k['cancellation_rate']:.1f}%")
cards[3].metric("Diversion rate",f"{k['diversion_rate']:.2f}%")
cards=st.columns(4)
cards[0].metric("Avg arrival delay",f"{k['avg_arrival_delay']:.1f} min")
cards[1].metric("Avg departure delay",f"{k['avg_departure_delay']:.1f} min")
cards[2].metric("Arrival delay rate",f"{k['arrival_delay_rate']:.1f}%")
cards[3].metric("Departure delay rate",f"{k['departure_delay_rate']:.1f}%")

st.divider()
performance=airline_performance(df)
left,right=st.columns(2)
with left:
    st.subheader("Average arrival delay by airline")
    if not performance.empty:
        st.bar_chart(performance.set_index("AIRLINE")[["avg_arrival_delay"]])
        st.caption("Lower average arrival delay indicates better on-time performance.")
with right:
    st.subheader("Departure delay vs arrival delay")
    operated=operated_flights(df)
    points=operated[["DEPARTURE_DELAY","ARRIVAL_DELAY"]].dropna()
    if len(points)>5000: points=points.sample(5000,random_state=42)
    if not points.empty: st.scatter_chart(points,x="DEPARTURE_DELAY",y="ARRIVAL_DELAY")
    st.caption(f"Pearson correlation: {k['delay_correlation']:.3f}")

st.divider()
left,right=st.columns(2)
with left:
    st.subheader("Average delay recovery by airline")
    if not performance.empty:
        recovery=performance.set_index("AIRLINE")[["avg_delay_recovery"]]
        st.bar_chart(recovery.sort_values("avg_delay_recovery"))
        st.caption("Recovery = arrival delay minus departure delay. Negative values indicate time recovered.")
with right:
    st.subheader("Reported delay causes")
    causes=delay_cause_summary(df)
    if not causes.empty:
        st.bar_chart(causes.set_index("cause"))
        st.caption("Reported delay minutes; cause fields may be incomplete.")

st.divider()
st.subheader("Delay patterns by scheduled departure hour")
hourly=hourly_performance(df)
if not hourly.empty:
    st.line_chart(hourly.set_index("SCHEDULED_DEPARTURE_HOUR")[["avg_departure_delay","avg_arrival_delay"]])

st.subheader("Airline performance table")
if not performance.empty:
    st.dataframe(performance.round(2),use_container_width=True,hide_index=True)
st.download_button("Download filtered flight records",df.to_csv(index=False).encode("utf-8"),"flight_delay_filtered.csv","text/csv")
st.caption("Dataset: 2015 Flight Delays and Cancellations — U.S. Department of Transportation, via Kaggle.")
