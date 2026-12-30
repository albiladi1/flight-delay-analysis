import pandas as pd
import pytest

from src.analysis import airline_performance, load_data, quick_kpis

def sample_csv(tmp_path):
    frame=pd.DataFrame({
        "AIRLINE":["AA","BB","AA","CC"],
        "ORIGIN_AIRPORT":["JFK","LAX","JFK","ORD"],
        "DESTINATION_AIRPORT":["LAX","JFK","ORD","JFK"],
        "SCHEDULED_DEPARTURE":[830,1545,2210,900],
        "DEPARTURE_DELAY":[10,-5,20,None],
        "ARRIVAL_DELAY":[5,-8,10,None],
        "CANCELLED":[0,0,0,1],"DIVERTED":[0,0,0,0],
        "YEAR":[2015]*4,"MONTH":[1,1,2,2],"DAY":[1,2,3,4],
    })
    path=tmp_path/"flights.csv"
    frame.to_csv(path,index=False)
    return path

def test_feature_engineering(tmp_path):
    df=load_data(sample_csv(tmp_path))
    assert df["IS_CANCELLED"].sum()==1
    assert df["SCHEDULED_DEPARTURE_HOUR"].iloc[0]==8
    assert str(df["FLIGHT_DATE"].iloc[0].date())=="2015-01-01"

def test_kpis_exclude_cancelled_from_delay_averages(tmp_path):
    k=quick_kpis(load_data(sample_csv(tmp_path)))
    assert k["total_flights"]==4
    assert k["operated_flights"]==3
    assert k["cancellation_rate"]==25
    assert k["avg_arrival_delay"]==pytest.approx(7/3)

def test_airline_performance_excludes_cancelled_flights(tmp_path):
    result=airline_performance(load_data(sample_csv(tmp_path)))
    assert set(result["AIRLINE"])=={"AA","BB"}

def test_missing_dataset_raises_helpful_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path/"missing.csv")


def test_delay_recovery_only_includes_late_departures(tmp_path):
    df=load_data(sample_csv(tmp_path))
    assert df.loc[0,"DELAY_RECOVERY"]==-5
    assert pd.isna(df.loc[1,"DELAY_RECOVERY"])
    assert df.loc[2,"DELAY_RECOVERY"]==-10
