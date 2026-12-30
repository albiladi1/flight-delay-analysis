"""Flight delay analysis utilities."""
from pathlib import Path
import pandas as pd

REQUIRED={"AIRLINE","ORIGIN_AIRPORT","DESTINATION_AIRPORT","SCHEDULED_DEPARTURE","DEPARTURE_DELAY","ARRIVAL_DELAY","CANCELLED","DIVERTED"}
CAUSES=["AIR_SYSTEM_DELAY","SECURITY_DELAY","AIRLINE_DELAY","LATE_AIRCRAFT_DELAY","WEATHER_DELAY"]

def load_data(csv_path,nrows=None):
    path=Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}. Save the Kaggle flight CSV as flights.csv.")
    df=pd.read_csv(path,low_memory=False,nrows=nrows)
    missing=sorted(REQUIRED-set(df.columns))
    if missing:
        raise ValueError("Missing required columns: "+", ".join(missing))
    for col in ["CANCELLED","DIVERTED","SCHEDULED_DEPARTURE","DEPARTURE_DELAY","ARRIVAL_DELAY"]+CAUSES:
        if col in df.columns:
            df[col]=pd.to_numeric(df[col],errors="coerce")
    df["CANCELLED"]=df["CANCELLED"].fillna(0).astype(int)
    df["DIVERTED"]=df["DIVERTED"].fillna(0).astype(int)
    df["IS_CANCELLED"]=df["CANCELLED"].eq(1)
    df["IS_DIVERTED"]=df["DIVERTED"].eq(1)
    df["IS_OPERATED"]=~(df["IS_CANCELLED"]|df["IS_DIVERTED"])
    df["IS_DELAYED_DEP"]=df["DEPARTURE_DELAY"].gt(0)
    df["IS_DELAYED_ARR"]=df["ARRIVAL_DELAY"].gt(0)
    hhmm=df["SCHEDULED_DEPARTURE"]
    valid=hhmm.ge(0)&hhmm.le(2359)&(hhmm%100).between(0,59)
    hour=(hhmm//100).where(valid)
    df["SCHEDULED_DEPARTURE_HOUR"]=hour.where(hour.between(0,23))
    if {"YEAR","MONTH","DAY"}.issubset(df.columns):
        parts=df[["YEAR","MONTH","DAY"]].apply(pd.to_numeric,errors="coerce")
        df["FLIGHT_DATE"]=pd.to_datetime(dict(year=parts["YEAR"],month=parts["MONTH"],day=parts["DAY"]),errors="coerce")
    # Compare arrival vs departure delay only for flights that departed late.
    # Negative values mean the flight recovered time before arrival.
    df["DELAY_RECOVERY"]=(df["ARRIVAL_DELAY"]-df["DEPARTURE_DELAY"]).where(df["DEPARTURE_DELAY"]>0)
    return df

def operated_flights(df):
    mask=df["IS_OPERATED"]&df["DEPARTURE_DELAY"].notna()&df["ARRIVAL_DELAY"].notna()
    return df.loc[mask].copy()

def quick_kpis(df):
    op=operated_flights(df)
    total=len(df)
    cancelled=int(df["IS_CANCELLED"].sum())
    diverted=int(df["IS_DIVERTED"].sum())
    return {
        "total_flights":total,"operated_flights":len(op),
        "cancelled_flights":cancelled,"diverted_flights":diverted,
        "cancellation_rate":cancelled/total*100 if total else 0.0,
        "diversion_rate":diverted/total*100 if total else 0.0,
        "avg_arrival_delay":float(op["ARRIVAL_DELAY"].mean()) if len(op) else 0.0,
        "avg_departure_delay":float(op["DEPARTURE_DELAY"].mean()) if len(op) else 0.0,
        "arrival_delay_rate":float(op["IS_DELAYED_ARR"].mean()*100) if len(op) else 0.0,
        "departure_delay_rate":float(op["IS_DELAYED_DEP"].mean()*100) if len(op) else 0.0,
        "delay_correlation":float(op["DEPARTURE_DELAY"].corr(op["ARRIVAL_DELAY"])) if len(op)>1 else float("nan"),
    }

def airline_performance(df):
    op=operated_flights(df)
    if op.empty: return pd.DataFrame()
    result=op.groupby("AIRLINE").agg(
        flights=("AIRLINE","size"),avg_arrival_delay=("ARRIVAL_DELAY","mean"),
        avg_departure_delay=("DEPARTURE_DELAY","mean"),
        arrival_delay_rate=("IS_DELAYED_ARR","mean"),
        departure_delay_rate=("IS_DELAYED_DEP","mean"),
        avg_delay_recovery=("DELAY_RECOVERY","mean")).reset_index()
    result["arrival_delay_rate"]*=100
    result["departure_delay_rate"]*=100
    return result.sort_values("avg_arrival_delay").reset_index(drop=True)

def delay_cause_summary(df):
    cols=[c for c in CAUSES if c in df.columns]
    if not cols: return pd.DataFrame(columns=["cause","delay_minutes"])
    totals=df[cols].fillna(0).clip(lower=0).sum().sort_values(ascending=False)
    labels={"AIR_SYSTEM_DELAY":"Air system","SECURITY_DELAY":"Security","AIRLINE_DELAY":"Airline","LATE_AIRCRAFT_DELAY":"Late aircraft","WEATHER_DELAY":"Weather"}
    return pd.DataFrame({"cause":[labels.get(c,c) for c in totals.index],"delay_minutes":totals.values})

def hourly_performance(df):
    op=operated_flights(df).dropna(subset=["SCHEDULED_DEPARTURE_HOUR"])
    if op.empty: return pd.DataFrame()
    return op.groupby("SCHEDULED_DEPARTURE_HOUR").agg(
        flights=("AIRLINE","size"),avg_departure_delay=("DEPARTURE_DELAY","mean"),
        avg_arrival_delay=("ARRIVAL_DELAY","mean")).reset_index()


def main():
    """Print a concise report when the module is run as a script."""
    import argparse
    parser = argparse.ArgumentParser(description="Summarise the 2015 flight delay dataset.")
    parser.add_argument("--data", default="flights.csv", help="Path to the flight CSV file.")
    parser.add_argument("--rows", type=int, default=None, help="Optional row limit for quick exploration.")
    args = parser.parse_args()
    data = load_data(args.data, nrows=args.rows)
    kpis = quick_kpis(data)
    print("\nFLIGHT DELAY ANALYSIS")
    print("=" * 28)
    for label, key, suffix in [
        ("Total records", "total_flights", ""),
        ("Operated flights", "operated_flights", ""),
        ("Cancelled flights", "cancelled_flights", ""),
        ("Diverted flights", "diverted_flights", ""),
        ("Cancellation rate", "cancellation_rate", "%"),
        ("Diversion rate", "diversion_rate", "%"),
        ("Average arrival delay", "avg_arrival_delay", " min"),
        ("Average departure delay", "avg_departure_delay", " min"),
        ("Arrival delay rate", "arrival_delay_rate", "%"),
        ("Departure delay rate", "departure_delay_rate", "%"),
        ("Departure/arrival correlation", "delay_correlation", ""),
    ]:
        value = kpis[key]
        shown = f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"
        print(f"{label:<32} {shown}{suffix}")
    print("\nAIRLINE PERFORMANCE (lowest average arrival delay first)")
    summary = airline_performance(data)
    if summary.empty:
        print("No operated flights with valid delay values.")
    else:
        print(summary.to_string(index=False, formatters={
            "avg_arrival_delay": "{:.2f}".format,
            "avg_departure_delay": "{:.2f}".format,
            "arrival_delay_rate": "{:.1f}%".format,
            "departure_delay_rate": "{:.1f}%".format,
            "avg_delay_recovery": "{:.2f}".format,
        }))

if __name__ == "__main__":
    main()
